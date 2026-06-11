"""
session_manager.py — Streamlit session_state helpers.

Provides a single, consistent interface to read and write the user's
login state across all pages.  All pages that need session data import
from here instead of accessing st.session_state directly.
"""

import streamlit as st


# ---------------------------------------------------------------------------
# Keys stored in st.session_state
# ---------------------------------------------------------------------------
_KEY_LOGGED_IN  = "logged_in"
_KEY_USER_ID    = "user_id"
_KEY_USER_NAME  = "user_name"
_KEY_USER_ROLE  = "user_role"
_KEY_USER_EMAIL = "user_email"
_KEY_CREATED_AT = "created_at"
_KEY_CURRENT_PAGE = "current_page"   # programmatic page navigation


# ---------------------------------------------------------------------------
# Initialise defaults (call once in streamlit_app.py before routing)
# ---------------------------------------------------------------------------

def init_session():
    """Ensure all session keys exist with sensible defaults."""
    defaults = {
        _KEY_LOGGED_IN:  False,
        _KEY_USER_ID:    None,
        _KEY_USER_NAME:  None,
        _KEY_USER_ROLE:  None,
        _KEY_USER_EMAIL: None,
        _KEY_CREATED_AT: None,
        _KEY_CURRENT_PAGE: None,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default


# ---------------------------------------------------------------------------
# Setters
# ---------------------------------------------------------------------------

def set_logged_in(user_id: int, name: str, role: str, email: str, created_at: str):
    """Populate session state after a successful login."""
    st.session_state[_KEY_LOGGED_IN]  = True
    st.session_state[_KEY_USER_ID]    = user_id
    st.session_state[_KEY_USER_NAME]  = name
    st.session_state[_KEY_USER_ROLE]  = role
    st.session_state[_KEY_USER_EMAIL] = email
    st.session_state[_KEY_CREATED_AT] = created_at


def clear_session():
    """Wipe all auth-related session data on logout."""
    st.session_state[_KEY_LOGGED_IN]  = False
    st.session_state[_KEY_USER_ID]    = None
    st.session_state[_KEY_USER_NAME]  = None
    st.session_state[_KEY_USER_ROLE]  = None
    st.session_state[_KEY_USER_EMAIL] = None
    st.session_state[_KEY_CREATED_AT] = None
    st.session_state[_KEY_CURRENT_PAGE] = None


def navigate_to(page: str):
    """Request a programmatic navigation to *page* on the next rerun."""
    st.session_state[_KEY_CURRENT_PAGE] = page


# ---------------------------------------------------------------------------
# Getters
# ---------------------------------------------------------------------------

def is_logged_in() -> bool:
    return bool(st.session_state.get(_KEY_LOGGED_IN, False))


def get_user_id() -> int | None:
    return st.session_state.get(_KEY_USER_ID)


def get_user_name() -> str | None:
    return st.session_state.get(_KEY_USER_NAME)


def get_user_role() -> str | None:
    return st.session_state.get(_KEY_USER_ROLE)


def get_user_email() -> str | None:
    return st.session_state.get(_KEY_USER_EMAIL)


def get_created_at() -> str | None:
    return st.session_state.get(_KEY_CREATED_AT)


def get_current_page() -> str | None:
    return st.session_state.get(_KEY_CURRENT_PAGE)


def pop_current_page() -> str | None:
    """Return and clear the pending programmatic page navigation."""
    page = st.session_state.get(_KEY_CURRENT_PAGE)
    st.session_state[_KEY_CURRENT_PAGE] = None
    return page
