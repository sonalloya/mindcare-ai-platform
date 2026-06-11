"""
auth/auth_routes.py — Flask blueprint for authentication API endpoints.

All business logic is delegated to auth_service.py.
Routes are thin: parse request → call service → return JSON.

Endpoints:
    POST /api/register  — Create a new user account
    POST /api/login     — Authenticate and return user data
    POST /api/logout    — Stateless logout acknowledgement
    GET  /api/user      — Return public profile for a given user_id
"""

import logging
from flask import Blueprint, request, jsonify

from auth.auth_service import register_user, login_user, get_user_by_id

logger = logging.getLogger(__name__)

# Blueprint prefix: /api  (routes become /api/register, /api/login, etc.)
auth_api_bp = Blueprint("auth_api", __name__, url_prefix="/api")


# ---------------------------------------------------------------------------
# POST /api/register
# ---------------------------------------------------------------------------

@auth_api_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user account.

    Expected JSON body:
        {
            "name":             "Jane Doe",
            "email":            "jane@example.com",
            "password":         "SecureP@ss1",
            "confirm_password": "SecureP@ss1",
            "role":             "student"
        }

    Success response (201):
        { "success": true, "message": "Registration successful.", "user_id": 1 }

    Error response (400):
        { "success": false, "message": "<reason>" }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "message": "Request body must be JSON."}), 400

    result = register_user(
        name=data.get("name", ""),
        email=data.get("email", ""),
        password=data.get("password", ""),
        confirm_password=data.get("confirm_password", ""),
        role=data.get("role", ""),
    )

    status_code = 201 if result["success"] else 400
    return jsonify(result), status_code


# ---------------------------------------------------------------------------
# POST /api/login
# ---------------------------------------------------------------------------

@auth_api_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticate a user.

    Expected JSON body:
        { "email": "jane@example.com", "password": "SecureP@ss1" }

    Success response (200):
        {
            "success": true,
            "message": "Login successful.",
            "user_id": 1,
            "name": "Jane Doe",
            "role": "student",
            "email": "jane@example.com",
            "created_at": "2026-06-08 ..."
        }

    Failure response (401):
        { "success": false, "message": "Invalid credentials." }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "message": "Request body must be JSON."}), 400

    result = login_user(
        email=data.get("email", ""),
        password=data.get("password", ""),
    )

    status_code = 200 if result["success"] else 401
    return jsonify(result), status_code


# ---------------------------------------------------------------------------
# POST /api/logout
# ---------------------------------------------------------------------------

@auth_api_bp.route("/logout", methods=["POST"])
def logout():
    """
    Stateless logout acknowledgement.

    The actual session teardown happens on the Streamlit frontend
    (clearing st.session_state).  This endpoint lets the frontend
    signal the logout event to the backend for future audit-log use.

    Response (200):
        { "success": true, "message": "Logged out successfully." }
    """
    # Optionally log the user_id for audit purposes
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    if user_id:
        logger.info(f"User logged out: id={user_id}")

    return jsonify({"success": True, "message": "Logged out successfully."}), 200


# ---------------------------------------------------------------------------
# GET /api/user?user_id=<id>
# ---------------------------------------------------------------------------

@auth_api_bp.route("/user", methods=["GET"])
def get_user():
    """
    Return the public profile for a given user.

    Query parameter:
        user_id (int) — required

    Success response (200):
        {
            "success": true,
            "user": {
                "id": 1,
                "name": "Jane Doe",
                "email": "jane@example.com",
                "role": "student",
                "created_at": "2026-06-08 ..."
            }
        }

    Error response (400 / 404):
        { "success": false, "message": "<reason>" }
    """
    user_id_param = request.args.get("user_id", "")

    if not user_id_param:
        return jsonify({"success": False, "message": "user_id query parameter is required."}), 400

    try:
        user_id = int(user_id_param)
    except ValueError:
        return jsonify({"success": False, "message": "user_id must be an integer."}), 400

    user = get_user_by_id(user_id)
    if user is None:
        return jsonify({"success": False, "message": "User not found."}), 404

    return jsonify({"success": True, "user": user}), 200
