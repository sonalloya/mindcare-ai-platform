"""
routes/auth_routes.py — Authentication route blueprint.

Phase 1: Structural placeholder only.
         Real authentication (registration, login, JWT) will be implemented
         in Phase 2.

Endpoints defined here:
    POST /api/auth/register  — placeholder
    POST /api/auth/login     — placeholder
    POST /api/auth/logout    — placeholder
"""

from flask import Blueprint, jsonify

# Blueprint prefix: /api/auth
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# ---------------------------------------------------------------------------
# Phase 1 Placeholders
# ---------------------------------------------------------------------------

@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Placeholder for user registration.
    Full implementation: Phase 2.
    """
    return jsonify({
        "status": "placeholder",
        "message": "Registration endpoint is not yet implemented. Coming in Phase 2.",
        "endpoint": "POST /api/auth/register"
    }), 200


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Placeholder for user login.
    Full implementation: Phase 2.
    """
    return jsonify({
        "status": "placeholder",
        "message": "Login endpoint is not yet implemented. Coming in Phase 2.",
        "endpoint": "POST /api/auth/login"
    }), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """
    Placeholder for user logout.
    Full implementation: Phase 2.
    """
    return jsonify({
        "status": "placeholder",
        "message": "Logout endpoint is not yet implemented. Coming in Phase 2.",
        "endpoint": "POST /api/auth/logout"
    }), 200
