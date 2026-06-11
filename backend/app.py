"""
app.py — Flask application entry point.

Responsibilities:
    1. Create and configure the Flask app instance.
    2. Register all route blueprints.
    3. Expose the health-check endpoint at GET /api/health.
    4. Initialize the SQLite database on startup.

Run:
    python app.py
"""

import logging
import sys
import os

from flask import Flask, jsonify
from flask_cors import CORS

# ---------------------------------------------------------------------------
# Path fix — ensure sibling modules (config, database, routes) are importable
# when app.py is executed directly from the backend/ folder.
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import active_config
from database import initialize_database
from routes import all_blueprints

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.DEBUG if active_config.DEBUG else logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Application Factory
# ---------------------------------------------------------------------------

def create_app(config=None) -> Flask:
    """
    Application factory — creates and configures the Flask app.

    Args:
        config: Optional configuration class override.

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)
    cfg = config or active_config

    # Load configuration from the selected config object
    app.config.from_object(cfg)

    # -----------------------------------------------------------------------
    # CORS — allow the Streamlit frontend to call Flask APIs
    # -----------------------------------------------------------------------
    CORS(app, origins=cfg.CORS_ORIGINS)

    # -----------------------------------------------------------------------
    # Register all blueprints
    # -----------------------------------------------------------------------
    for blueprint in all_blueprints:
        app.register_blueprint(blueprint)
        logger.debug(f"Registered blueprint: {blueprint.name}")

    # -----------------------------------------------------------------------
    # Core routes
    # -----------------------------------------------------------------------

    @app.route("/api/health", methods=["GET"])
    def health_check():
        """
        Health-check endpoint.

        Returns:
            JSON confirmation that the API is running.

        Example response:
            {
                "status": "running",
                "message": "Mental Health Support System API is active"
            }
        """
        return jsonify({
            "status": "running",
            "message": "Mental Health Support System API is active",
            "version": cfg.APP_VERSION,
            "app_name": cfg.APP_NAME,
        }), 200

    @app.route("/api/info", methods=["GET"])
    def api_info():
        """Return a summary of available API endpoints."""
        return jsonify({
            "api_version": cfg.APP_VERSION,
            "phase": "Phase 5 — Counseling Appointment Management",
            "endpoints": {
                "GET  /api/health":         "Health check",
                "GET  /api/info":           "API endpoint map",
                "POST /api/register":       "User registration (✅ live)",
                "POST /api/login":          "User login (✅ live)",
                "POST /api/logout":         "User logout (✅ live)",
                "GET  /api/user":           "Get user profile by user_id (✅ live)",
                "GET  /api/chat/...":       "AI Chat Endpoints (✅ live)",
                "GET  /api/appointments/counselors": "List counselors (✅ live)",
                "POST /api/appointments/book": "Book appointment (✅ live)",
                "GET  /api/appointments/student/<id>": "Student appointments (✅ live)",
                "GET  /api/appointments/counselor/<id>": "Counselor appointments (✅ live)",
                "PUT  /api/appointments/<id>/status": "Update status (✅ live)",
                "GET  /api/notifications/<id>": "Get user notifications (✅ live)",
            }
        }), 200

    # -----------------------------------------------------------------------
    # 404 / 500 error handlers
    # -----------------------------------------------------------------------

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Endpoint not found", "status": 404}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error", "status": 500}), 500

    return app


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("=== Mental Health Support System — Backend Starting ===")

    # Initialize the database before serving requests
    db_ok = initialize_database()
    if not db_ok:
        logger.error("Database initialization failed. Exiting.")
        sys.exit(1)

    logger.info(f"Database ready at: {active_config.DATABASE_PATH}")

    # Ensure upload folder exists
    os.makedirs(active_config.UPLOAD_FOLDER, exist_ok=True)
    logger.info(f"Uploads folder ready at: {active_config.UPLOAD_FOLDER}")

    # Create and run the Flask app
    app = create_app()
    logger.info(
        f"Flask server starting on http://{active_config.HOST}:{active_config.PORT}"
    )
    app.run(
        host=active_config.HOST,
        port=active_config.PORT,
        debug=active_config.DEBUG,
    )
