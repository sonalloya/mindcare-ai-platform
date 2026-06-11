# backend/auth/__init__.py
# Makes the auth/ directory a Python package.
# Exports the Flask blueprint and key service functions for convenience.

from .auth_routes import auth_api_bp
from .auth_service import register_user, login_user, get_user_by_id

__all__ = ["auth_api_bp", "register_user", "login_user", "get_user_by_id"]
