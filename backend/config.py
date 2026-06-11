"""
config.py — Centralized configuration for the Mental Health Support System.

All application settings, paths, and future API placeholders are defined here.
Modify this file to adapt settings for development, staging, or production.
"""

import os
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

# ---------------------------------------------------------------------------
# Base Directories
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# ---------------------------------------------------------------------------
# Database Configuration
# ---------------------------------------------------------------------------
DATABASE_DIR = os.path.join(PROJECT_ROOT, "database")
DATABASE_NAME = "mental_health.db"
DATABASE_PATH = os.path.join(DATABASE_DIR, DATABASE_NAME)

# ---------------------------------------------------------------------------
# Upload Configuration (Phase 6)
# ---------------------------------------------------------------------------
UPLOAD_FOLDER_PATH = os.path.join(BASE_DIR, "uploads")
MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50 MB max upload limit

# ---------------------------------------------------------------------------
# Flask Application Settings
# ---------------------------------------------------------------------------
class Config:
    """Base configuration class."""

    # General
    APP_NAME = "Digital Mental Health & Psychological Support System"
    APP_VERSION = "1.0.0"
    DEBUG = False
    TESTING = False

    # Database
    DATABASE_PATH = DATABASE_PATH

    # Uploads
    UPLOAD_FOLDER = UPLOAD_FOLDER_PATH
    MAX_CONTENT_LENGTH = MAX_UPLOAD_SIZE

    # Server
    HOST = "0.0.0.0"
    PORT = 5000

    # Security (placeholders — implement in Phase 2)
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_EXPIRY_HOURS = 24

    # Future: Gemini AI API (Phase 3+)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = "gemini-pro"

    # Future: Email / Notifications (Phase 4+)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")

    # CORS — allow Streamlit frontend to talk to Flask API
    CORS_ORIGINS = ["http://localhost:8501", "http://127.0.0.1:8501"]


class DevelopmentConfig(Config):
    """Development-specific overrides."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific overrides."""
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")   # Must be set in environment


# Active configuration — set via environment variable APP_ENV
_ENV_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
active_config = _ENV_MAP.get(os.environ.get("APP_ENV", "development"), DevelopmentConfig)
