"""
routes/__init__.py — Route package initializer.

All Flask blueprints are imported and registered here so that app.py
only needs a single import.  Add new blueprints in this file as the
project grows.

Phase 1: auth placeholder blueprint (routes/auth_routes.py)
Phase 2: real auth blueprint (auth/auth_routes.py) — replaces placeholder
"""

# Phase 2: real authentication blueprint
from auth.auth_routes import auth_api_bp
# Phase 4: AI chatbot blueprint
from routes.ai_routes import ai_routes_bp
# Phase 5: Appointments & Notifications blueprint
from appointments.appointment_routes import appointment_routes_bp, notification_routes_bp
# Phase 6: Resources blueprint
from resources.resource_routes import resource_routes_bp, upload_routes_bp
# Phase 7: Forum blueprint
from forum.forum_routes import forum_routes_bp
# Phase 8: Analytics blueprint
from analytics.analytics_routes import analytics_routes_bp
# Phase 9: Admin User Management
from admin.user_routes import user_routes_bp

# Expose the list of all blueprints for easy registration in app.py
all_blueprints = [
    auth_api_bp,             # POST /api/register, /api/login, /api/logout, GET /api/user
    ai_routes_bp,            # AI Chat routes
    appointment_routes_bp,   # Appointments routes
    notification_routes_bp,  # Notifications routes
    resource_routes_bp,      # Resource management routes
    upload_routes_bp,        # File upload serving routes
    forum_routes_bp,         # Community forum routes
    analytics_routes_bp,     # Analytics and reporting routes
    user_routes_bp,          # Admin User Management routes
    # Future blueprints:
    # mood_bp,            # Phase 2 — mood tracking
    # counseling_bp,      # Phase 3 — session booking
    # resources_bp,       # Phase 4 — resource hub
]

__all__ = ["all_blueprints", "auth_api_bp", "ai_routes_bp", "appointment_routes_bp", "notification_routes_bp", "resource_routes_bp", "upload_routes_bp"]
