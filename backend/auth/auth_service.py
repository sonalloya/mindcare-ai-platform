"""
auth/auth_service.py — Authentication business logic.

All auth operations are isolated here so that routes stay thin and
testable.  This layer interacts directly with the SQLite database via
the shared database.py helpers.

Functions:
    hash_password(password)         — bcrypt hash a plain-text password
    verify_password(password, hash) — check a plain-text password against a hash
    validate_email(email)           — regex email validation
    register_user(...)              — validate inputs and create a new user row
    login_user(email, password)     — authenticate and return user data
    get_user_by_id(user_id)         — fetch a user record by primary key
"""

import re
import logging
import bcrypt

# database.py is importable because backend/ is on sys.path (set in app.py)
from database import execute_query, execute_insert

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Valid roles — single source of truth
# ---------------------------------------------------------------------------
VALID_ROLES = {"student", "counselor", "admin"}


# ---------------------------------------------------------------------------
# Password Helpers
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """
    Hash a plain-text password with bcrypt.

    Args:
        password: The user's plain-text password.

    Returns:
        A UTF-8 decoded bcrypt hash string safe for SQLite storage.
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain-text password against a stored bcrypt hash.

    Args:
        plain_password:  The password the user supplied at login.
        hashed_password: The bcrypt hash retrieved from the database.

    Returns:
        True if the password matches, False otherwise.
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


# ---------------------------------------------------------------------------
# Validation Helpers
# ---------------------------------------------------------------------------

def validate_email(email: str) -> bool:
    """Return True if *email* matches a basic RFC-5322 pattern."""
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def _email_exists(email: str) -> bool:
    """Return True if an account with this email is already registered."""
    rows = execute_query(
        "SELECT id FROM users WHERE email = ?", (email.strip().lower(),)
    )
    return len(rows) > 0


# ---------------------------------------------------------------------------
# Core Service Functions
# ---------------------------------------------------------------------------

def register_user(
    name: str,
    email: str,
    password: str,
    confirm_password: str,
    role: str,
) -> dict:
    """
    Validate inputs and insert a new user into the database.

    Args:
        name:             Full display name.
        email:            Email address (will be lower-cased before storage).
        password:         Plain-text password (will be hashed before storage).
        confirm_password: Must match *password*.
        role:             One of student | counselor | admin.

    Returns:
        dict with keys:
            success (bool)
            message (str)
            user_id (int|None) — populated on success
    """
    # ------------------------------------------------------------------
    # 1. Field presence check
    # ------------------------------------------------------------------
    if not all([name.strip(), email.strip(), password.strip(), role.strip()]):
        return {"success": False, "message": "All fields are required.", "user_id": None}

    # ------------------------------------------------------------------
    # 2. Name length
    # ------------------------------------------------------------------
    if len(name.strip()) < 2:
        return {"success": False, "message": "Name must be at least 2 characters.", "user_id": None}

    # ------------------------------------------------------------------
    # 3. Email format
    # ------------------------------------------------------------------
    if not validate_email(email):
        return {"success": False, "message": "Please enter a valid email address.", "user_id": None}

    # ------------------------------------------------------------------
    # 4. Role validation
    # ------------------------------------------------------------------
    if role.strip().lower() not in VALID_ROLES:
        return {"success": False, "message": f"Invalid role. Choose from: {', '.join(VALID_ROLES)}.", "user_id": None}

    # ------------------------------------------------------------------
    # 5. Password length
    # ------------------------------------------------------------------
    if len(password) < 8:
        return {"success": False, "message": "Password must be at least 8 characters.", "user_id": None}

    # ------------------------------------------------------------------
    # 6. Password confirmation
    # ------------------------------------------------------------------
    if password != confirm_password:
        return {"success": False, "message": "Passwords do not match.", "user_id": None}

    # ------------------------------------------------------------------
    # 7. Duplicate email check
    # ------------------------------------------------------------------
    if _email_exists(email):
        return {"success": False, "message": "An account with this email already exists.", "user_id": None}

    # ------------------------------------------------------------------
    # 8. Hash password and insert
    # ------------------------------------------------------------------
    try:
        hashed_pw = hash_password(password)
        user_id = execute_insert(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (
                name.strip(),
                email.strip().lower(),
                hashed_pw,
                role.strip().lower(),
            ),
        )
        if user_id is None:
            return {"success": False, "message": "Database error. Please try again.", "user_id": None}

        logger.info(f"New user registered: id={user_id}, email={email}, role={role}")
        return {"success": True, "message": "Registration successful.", "user_id": user_id}

    except Exception as e:
        logger.error(f"Registration error: {e}")
        return {"success": False, "message": "An unexpected error occurred.", "user_id": None}


def login_user(email: str, password: str) -> dict:
    """
    Authenticate a user by email and password.

    Args:
        email:    The user's registered email.
        password: The plain-text password to verify.

    Returns:
        dict with keys:
            success  (bool)
            message  (str)
            user_id  (int|None)
            name     (str|None)
            role     (str|None)
            email    (str|None)
            created_at (str|None)
    """
    _empty_auth = {
        "success": False,
        "message": "Invalid credentials.",
        "user_id": None,
        "name": None,
        "role": None,
        "email": None,
        "created_at": None,
    }

    # Basic field check
    if not email.strip() or not password.strip():
        _empty_auth["message"] = "Email and password are required."
        return _empty_auth

    # Fetch user row
    rows = execute_query(
        "SELECT id, name, email, password, role, created_at FROM users WHERE email = ?",
        (email.strip().lower(),),
    )

    if not rows:
        return _empty_auth          # Email not found — same message to prevent enumeration

    user_row = rows[0]
    stored_hash = user_row["password"]

    # Verify password using bcrypt
    if not verify_password(password, stored_hash):
        return _empty_auth

    logger.info(f"User logged in: id={user_row['id']}, email={user_row['email']}")
    return {
        "success": True,
        "message": "Login successful.",
        "user_id": user_row["id"],
        "name": user_row["name"],
        "role": user_row["role"],
        "email": user_row["email"],
        "created_at": str(user_row["created_at"]),
    }


def get_user_by_id(user_id: int) -> dict | None:
    """
    Fetch a user's public profile by their primary-key ID.

    Args:
        user_id: Integer primary key.

    Returns:
        Dict with user fields (no password), or None if not found.
    """
    rows = execute_query(
        "SELECT id, name, email, role, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    if not rows:
        return None

    row = rows[0]
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "created_at": str(row["created_at"]),
    }
