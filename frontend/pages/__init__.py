# pages/__init__.py
# Makes the pages/ directory a Python package.

from . import home, login, register, dashboard, profile
from . import ai_chat, counseling, resources, community, wellness_tracker
from . import role_pages

__all__ = [
    "home", "login", "register",
    "dashboard", "profile",
    "ai_chat", "counseling", "resources", "community", "wellness_tracker",
    "role_pages",
]
