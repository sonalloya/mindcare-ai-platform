"""
api_client.py — Thin HTTP client for calling the Flask backend.

All frontend pages import from this module instead of using `requests`
directly.  This keeps the backend base-URL in one place and provides
consistent error handling.

Usage:
    from api_client import register, login, logout, get_user
"""

import requests
import logging

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Backend base URL — change this if Flask runs on a different host/port
# ---------------------------------------------------------------------------
BACKEND_URL = "http://localhost:5000"
TIMEOUT = 8   # seconds


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _post(endpoint: str, payload: dict) -> dict:
    """
    POST JSON to the Flask API and return the parsed response.

    Returns a dict.  On network/timeout errors returns:
        { "success": False, "message": "<error description>" }
    """
    url = f"{BACKEND_URL}{endpoint}"
    try:
        resp = requests.post(url, json=payload, timeout=TIMEOUT)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "❌ Cannot connect to the backend. Make sure Flask is running on port 5000.",
        }
    except requests.exceptions.Timeout:
        return {"success": False, "message": "⏱️ Request timed out. Please try again."}
    except Exception as e:
        logger.error(f"API POST error [{endpoint}]: {e}")
        return {"success": False, "message": f"Unexpected error: {e}"}

def _post_multipart(endpoint: str, data: dict, files: dict) -> dict:
    """
    POST multipart/form-data to the Flask API.
    """
    url = f"{BACKEND_URL}{endpoint}"
    try:
        resp = requests.post(url, data=data, files=files, timeout=30)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"success": False, "message": "❌ Cannot connect to the backend."}
    except requests.exceptions.Timeout:
        return {"success": False, "message": "⏱️ Request timed out during upload."}
    except Exception as e:
        logger.error(f"API Upload error [{endpoint}]: {e}")
        return {"success": False, "message": f"Unexpected error: {e}"}


def _delete(endpoint: str, payload: dict = None) -> dict:
    """
    DELETE to the Flask API and return the parsed response.
    """
    url = f"{BACKEND_URL}{endpoint}"
    try:
        resp = requests.delete(url, json=payload, timeout=TIMEOUT)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "❌ Cannot connect to the backend. Make sure Flask is running on port 5000.",
        }
    except requests.exceptions.Timeout:
        return {"success": False, "message": "⏱️ Request timed out. Please try again."}
    except Exception as e:
        logger.error(f"API DELETE error [{endpoint}]: {e}")
        return {"success": False, "message": f"Unexpected error: {e}"}


def _get(endpoint: str, params: dict = None) -> dict:
    """
    GET from the Flask API and return the parsed response.
    """
    url = f"{BACKEND_URL}{endpoint}"
    try:
        resp = requests.get(url, params=params, timeout=TIMEOUT)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "❌ Cannot connect to the backend. Make sure Flask is running on port 5000.",
        }
    except requests.exceptions.Timeout:
        return {"success": False, "message": "⏱️ Request timed out. Please try again."}
    except Exception as e:
        logger.error(f"API GET error [{endpoint}]: {e}")
        return {"success": False, "message": f"Unexpected error: {e}"}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def register(name: str, email: str, password: str, confirm_password: str, role: str) -> dict:
    """Call POST /api/register."""
    return _post("/api/register", {
        "name": name,
        "email": email,
        "password": password,
        "confirm_password": confirm_password,
        "role": role,
    })


def login(email: str, password: str) -> dict:
    """Call POST /api/login."""
    return _post("/api/login", {"email": email, "password": password})


def logout(user_id: int = None) -> dict:
    """Call POST /api/logout."""
    payload = {"user_id": user_id} if user_id else {}
    return _post("/api/logout", payload)


def get_user(user_id: int) -> dict:
    """Call GET /api/user?user_id=<id>."""
    return _get("/api/user", params={"user_id": user_id})


def health_check() -> dict:
    """Call GET /api/health — used to test backend connectivity."""
    return _get("/api/health")


# ---------------------------------------------------------------------------
# AI Chat Methods (Phase 4)
# ---------------------------------------------------------------------------

def get_chat_sessions(user_id: int) -> dict:
    """List all sessions for a user."""
    return _get("/api/chat/sessions", params={"user_id": user_id})


def create_chat_session(user_id: int) -> dict:
    """Create a new chat session."""
    return _post("/api/chat/sessions", {"user_id": user_id})


def delete_chat_session(session_id: int, user_id: int) -> dict:
    """Delete a chat session."""
    return _delete(f"/api/chat/sessions/{session_id}", payload={"user_id": user_id})


def get_chat_messages(session_id: int) -> dict:
    """Get message history for a session."""
    return _get(f"/api/chat/sessions/{session_id}/messages")


def send_chat_message(user_id: int, session_id: int | None, message: str) -> dict:
    """Send a message to the AI and get a response."""
    return _post("/api/chat/message", {
        "user_id": user_id,
        "session_id": session_id,
        "message": message
    })

# ---------------------------------------------------------------------------
# Phase 5: Appointments & Notifications API Methods
# ---------------------------------------------------------------------------

def get_counselors() -> dict:
    """Fetch list of all counselors."""
    return _get("/api/appointments/counselors")

def book_appointment(student_id: int, counselor_id: int, date: str, time: str, reason: str) -> dict:
    """Book a new appointment."""
    return _post("/api/appointments/book", {
        "student_id": student_id,
        "counselor_id": counselor_id,
        "date": date,
        "time": time,
        "reason": reason
    })

def get_student_appointments(student_id: int) -> dict:
    """Get appointments for a student."""
    return _get(f"/api/appointments/student/{student_id}")

def get_counselor_appointments(counselor_id: int) -> dict:
    """Get appointments for a counselor."""
    return _get(f"/api/appointments/counselor/{counselor_id}")

def get_all_appointments() -> dict:
    """Get all appointments (Admin)."""
    return _get("/api/appointments/all")

def update_appointment_status(appointment_id: int, counselor_id: int, status: str) -> dict:
    """Update appointment status."""
    url = f"{BACKEND_URL}/api/appointments/{appointment_id}/status"
    try:
        import requests
        resp = requests.put(url, json={"counselor_id": counselor_id, "status": status}, timeout=8)
        return resp.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

# =====================================================================
# Phase 7: Community Forum
# =====================================================================

def get_forum_posts(category="All"):
    try:
        res = requests.get(f"{BACKEND_URL}/api/forum/posts", params={"category": category}, timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def create_forum_post(user_id: int, title: str, content: str, category: str, is_anonymous: bool):
    try:
        res = requests.post(f"{BACKEND_URL}/api/forum/posts", json={
            "user_id": user_id, "title": title, "content": content,
            "category": category, "is_anonymous": is_anonymous
        }, timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def delete_forum_post(post_id: int):
    try:
        res = requests.delete(f"{BACKEND_URL}/api/forum/posts/{post_id}", timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_forum_comments(post_id: int):
    try:
        res = requests.get(f"{BACKEND_URL}/api/forum/posts/{post_id}/comments", timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def add_forum_comment(post_id: int, user_id: int, content: str, is_anonymous: bool):
    try:
        res = requests.post(f"{BACKEND_URL}/api/forum/posts/{post_id}/comments", json={
            "user_id": user_id, "content": content, "is_anonymous": is_anonymous
        }, timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def delete_forum_comment(comment_id: int):
    try:
        res = requests.delete(f"{BACKEND_URL}/api/forum/comments/{comment_id}", timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def toggle_forum_reaction(post_id: int, user_id: int, reaction_type: str = "like"):
    try:
        res = requests.post(f"{BACKEND_URL}/api/forum/posts/{post_id}/react", json={
            "user_id": user_id, "reaction_type": reaction_type
        }, timeout=5)
        return res.json()
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_notifications(user_id: int) -> dict:
    """Get user notifications."""
    return _get(f"/api/notifications/{user_id}")

def mark_notifications_read(user_id: int) -> dict:
    """Mark all notifications as read."""
    return _post(f"/api/notifications/{user_id}/read", {})

# ---------------------------------------------------------------------------
# Phase 6: Resources API Methods
# ---------------------------------------------------------------------------

def get_resources() -> dict:
    """Fetch list of all resources."""
    return _get("/api/resources")

def create_resource(data: dict, files: dict) -> dict:
    """Upload a new resource."""
    return _post_multipart("/api/resources", data, files)

def delete_resource(resource_id: int) -> dict:
    """Delete a resource."""
    return _delete(f"/api/resources/{resource_id}")

def log_resource_view(resource_id: int, user_id: int) -> dict:
    """Log a resource view event."""
    return _post(f"/api/resources/{resource_id}/view", {"user_id": user_id})

# =====================================================================
# Phase 8: Analytics
# =====================================================================

def get_student_analytics(user_id: int) -> dict:
    return _get(f"/api/analytics/student/{user_id}")

def get_counselor_analytics(counselor_id: int) -> dict:
    return _get(f"/api/analytics/counselor/{counselor_id}")

def get_admin_analytics() -> dict:
    return _get("/api/analytics/admin/summary")

def get_analytics_export() -> dict:
    return _get("/api/analytics/export/data")

# =====================================================================
# Phase 9: User Management (Admin)
# =====================================================================

def get_all_users() -> dict:
    return _get("/api/admin/users")

def add_counselor(name: str, email: str, password: str, specialization: str) -> dict:
    return _post("/api/admin/counselors", {
        "name": name,
        "email": email,
        "password": password,
        "specialization": specialization
    })

def delete_counselor(user_id: int) -> dict:
    return _delete(f"/api/admin/counselors/{user_id}")
