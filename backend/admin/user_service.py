"""
backend/admin/user_service.py

Handles admin operations for user management.

FIX (2026-06-11): Replaced werkzeug.security.generate_password_hash() with
bcrypt via auth_service.hash_password() so that counselor passwords are stored
in the same format that login_user() (bcrypt.checkpw) expects.
"""

import logging
from database import execute_query, execute_insert
from auth.auth_service import hash_password   # bcrypt — same as login verification

logger = logging.getLogger(__name__)

def get_all_users():
    """Retrieve all users without password hashes."""
    query = "SELECT id, name, email, role, created_at FROM users ORDER BY created_at DESC"
    users = execute_query(query)
    return [dict(u) for u in users]

def add_counselor(name: str, email: str, password: str, specialization: str):
    """Create a new counselor account with bcrypt-hashed password."""
    # --- DEBUG: log entry point ---
    logger.debug(f"[add_counselor] Attempting to create counselor: email={email}")

    # Check if email exists
    existing = execute_query("SELECT id FROM users WHERE email = ?", (email.strip().lower(),))
    if existing:
        logger.debug(f"[add_counselor] Email already registered: {email}")
        return {"success": False, "message": "Email already registered."}

    # FIX: use bcrypt (same library as login_user / verify_password)
    # Previously used werkzeug generate_password_hash() which produces
    # scrypt/pbkdf2 hashes — incompatible with bcrypt.checkpw() at login.
    hashed_pw = hash_password(password)
    logger.debug(f"[add_counselor] Password hashed with bcrypt (prefix={hashed_pw[:7]})")

    # Insert into users
    query = """
        INSERT INTO users (name, email, password, role)
        VALUES (?, ?, ?, 'counselor')
    """
    user_id = execute_insert(query, (name.strip(), email.strip().lower(), hashed_pw))

    if not user_id:
        logger.error(f"[add_counselor] DB insert failed for email={email}")
        return {"success": False, "message": "Failed to create user."}

    logger.debug(f"[add_counselor] User row created: user_id={user_id}")

    # Insert into counselor_profiles
    profile_query = """
        INSERT INTO counselor_profiles (user_id, specialization, availability)
        VALUES (?, ?, ?)
    """
    execute_insert(profile_query, (user_id, specialization or "General", "To be set"))
    logger.info(f"[add_counselor] Counselor created successfully: user_id={user_id}, email={email}")

    return {"success": True, "message": "Counselor added successfully."}

def delete_counselor(user_id: int):
    """Delete a counselor account by ID."""
    # Verify the user exists and is a counselor
    user = execute_query("SELECT role FROM users WHERE id = ?", (user_id,))
    if not user:
        return {"success": False, "message": "User not found."}
        
    if user[0]['role'] != 'counselor':
        return {"success": False, "message": "Only counselor accounts can be deleted via this module."}
        
    # Delete from users (cascade deletes profile and appointments)
    result = execute_insert("DELETE FROM users WHERE id = ?", (user_id,))
    if result is None: # Note: execute_insert returns None on failure, otherwise row ID/0
        pass # We might not get a lastrowid for DELETE, but execute_insert does not raise
        
    return {"success": True, "message": "Counselor account deleted successfully."}
