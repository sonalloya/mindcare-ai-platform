"""
streamlit_app.py — Main Streamlit application entry point (Phase 3).

Phase 3 updates:
    - Delegates sidebar rendering to components/sidebar.py
    - Full role-based routing (Student / Counselor / Admin)
    - Routes to all placeholder module pages
    - Extended CSS with Phase 3 component styles

Run:
    streamlit run streamlit_app.py
"""

import sys
import os

import streamlit as st

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Pages
from pages import (
    home, login, register,
    dashboard, profile,
    ai_chat, counseling, counselor_dashboard, admin_appointments, admin_resources,
    resources, community, wellness_tracker,
    role_pages,
)
# Components
from components.sidebar import (
    render_sidebar,
    PAGE_HOME, PAGE_LOGIN, PAGE_REGISTER,
    PAGE_DASHBOARD, PAGE_PROFILE,
    PAGE_AI_CHAT, PAGE_COUNSELING, PAGE_RESOURCES, PAGE_COMMUNITY,
    PAGE_APPOINTMENTS,
    PAGE_USER_MGMT, PAGE_ANALYTICS, PAGE_ADM_RESOURCES,
)
import session_manager as sm
import api_client

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MindCare — Mental Health Support System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://www.mentalhealth.gov/",
        "About": "Digital Mental Health & Psychological Support System — Phase 3",
    },
)

# Initialise session defaults
sm.init_session()

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
st.markdown("""<style>
/* ============================================================
   GOOGLE FONT
   ============================================================ */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ============================================================
   ROOT DESIGN TOKENS (Modern SaaS Theme)
   ============================================================ */
:root {
  --bg-primary: #0F172A;
  --bg-secondary: #1E293B;
  --bg-card: #1E293B;
  --accent-primary: #8B5CF6;
  --accent-secondary: #3B82F6;
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;
  --text-muted: #64748B;
  --border-color: #334155;
  --success: #10B981;
  --warning: #F59E0B;
  --danger: #EF4444;
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --shadow-sm: 0 4px 6px -1px rgba(0,0,0,0.1);
  --shadow-md: 0 10px 15px -3px rgba(0,0,0,0.1);
  --shadow-glow: 0 0 15px rgba(139, 92, 246, 0.3);
}

/* ============================================================
   BASE
   ============================================================ */
html, body, [class*="css"] {
  font-family: 'Inter', sans-serif !important;
  background-color: var(--bg-primary) !important;
  color: var(--text-primary) !important;
}

.main .block-container {
  padding: 2rem 3rem 4rem 3rem;
  max-width: 1400px;
}

/* ============================================================
   SIDEBAR (Glassmorphism)
   ============================================================ */
section[data-testid="stSidebar"] {
  background-color: rgba(15, 23, 42, 0.95) !important;
  backdrop-filter: blur(12px) !important;
  border-right: 1px solid var(--border-color) !important;
}

section[data-testid="stSidebar"] * {
  color: var(--text-primary) !important;
}

[data-testid="stSidebarNav"] {
  display: none !important;
}

.nav-section-label {
  font-size: 0.7rem !important;
  font-weight: 600 !important;
  color: var(--text-muted) !important;
  letter-spacing: 0.05em !important;
  text-transform: uppercase;
  margin: 1rem 0 0.5rem !important;
  padding-left: 0.5rem !important;
}

/* ============================================================
   NATIVE CONTAINERS (Cards)
   ============================================================ */

/* Hide header anchor links */
h1 a, h2 a, h3 a, h4 a, h5 a, h6 a {
  display: none !important;
}

/* ============================================================
   BUTTONS
   ============================================================ */
[data-testid="stButton"] > button {
  background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary)) !important;
  color: #fff !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  padding: 0.5rem 1rem !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  transition: transform 0.2s, box-shadow 0.2s !important;
}

[data-testid="stButton"] > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 4px 12px rgba(139, 92, 246, 0.4) !important;
}

[data-testid="stButton"] > button:active {
  transform: translateY(1px) !important;
}

[data-testid="stButton"] > button:disabled {
  opacity: 0.5 !important;
  cursor: not-allowed !important;
  transform: none !important;
  box-shadow: none !important;
}

/* ============================================================
   METRICS
   ============================================================ */
[data-testid="stMetricValue"] {
  font-size: 2rem !important;
  font-weight: 800 !important;
  background: -webkit-linear-gradient(45deg, var(--accent-primary), var(--accent-secondary));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

[data-testid="stMetricLabel"] {
  font-size: 1rem !important;
  color: var(--text-secondary) !important;
  font-weight: 600 !important;
}

/* ============================================================
   FORMS & INPUTS
   ============================================================ */
input[type="text"], input[type="password"], input[type="email"], select, textarea {
  background-color: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
  padding: 0.75rem !important;
  transition: border-color 0.2s, box-shadow 0.2s !important;
}

input:focus, select:focus, textarea:focus {
  border-color: var(--accent-primary) !important;
  box-shadow: 0 0 0 3px rgba(91, 141, 239, 0.15) !important;
  outline: none !important;
}

/* ============================================================
   MISC UTILITIES
   ============================================================ */
[data-testid="stAlert"] {
  background: rgba(91, 141, 239, 0.1) !important;
  border-left: 4px solid var(--accent-primary) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
}

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page Router
# ---------------------------------------------------------------------------

def _route(page: str, role: str):
    """Map a page name string to its render function with strict role validation."""
    
    GUEST_PAGES = {PAGE_HOME, PAGE_LOGIN, PAGE_REGISTER}
    SHARED_PAGES = {PAGE_DASHBOARD, PAGE_PROFILE}
    STUDENT_PAGES = {PAGE_AI_CHAT, PAGE_COUNSELING, PAGE_RESOURCES, PAGE_COMMUNITY}
    COUNSELOR_PAGES = {PAGE_APPOINTMENTS, PAGE_COMMUNITY}
    ADMIN_PAGES = {PAGE_USER_MGMT, PAGE_ANALYTICS, PAGE_ADM_RESOURCES, PAGE_COMMUNITY}

    # -- Access Control Validation --
    if not sm.is_logged_in():
        if page not in GUEST_PAGES:
            home.render()
            return
    else:
        if page in GUEST_PAGES:
            dashboard.render()
            return
            
        allowed_pages = set(SHARED_PAGES)
        if role == "student":
            allowed_pages.update(STUDENT_PAGES)
        elif role == "counselor":
            allowed_pages.update(COUNSELOR_PAGES)
        elif role == "admin":
            allowed_pages.update(ADMIN_PAGES)
            
        if page not in allowed_pages:
            st.error(f"🚫 Unauthorized Access. Your role ({role}) does not have permission to view this page.")
            st.stop()
            return

    # --- Routing ---
    if page == PAGE_HOME:
        home.render()
    elif page == PAGE_LOGIN:
        login.render()
    elif page == PAGE_REGISTER:
        register.render()
    elif page == PAGE_DASHBOARD:
        dashboard.render()
    elif page == PAGE_PROFILE:
        profile.render()
    elif page == PAGE_AI_CHAT:
        ai_chat.render()
    elif page == PAGE_COUNSELING:
        counseling.render()
    elif page == PAGE_RESOURCES:
        resources.render()
    elif page == PAGE_COMMUNITY:
        community.render()
    elif page == PAGE_APPOINTMENTS:
        counselor_dashboard.render()
    elif page == PAGE_USER_MGMT:
        role_pages.render_user_management()
    elif page == PAGE_ANALYTICS:
        admin_appointments.render()
    elif page == PAGE_ADM_RESOURCES:
        admin_resources.render()
    else:
        dashboard.render()


# ---------------------------------------------------------------------------
# Main Entry Point
# ---------------------------------------------------------------------------

def main():
    """Initialise session, render sidebar, and route to the active page."""

    # Consume any programmatic navigation set by card buttons / login redirect
    pending_page = sm.pop_current_page()

    # Render sidebar → returns selected page name
    selected_page = render_sidebar(pending_page=pending_page)

    role = (sm.get_user_role() or "student").lower()
    _route(selected_page, role)


if __name__ == "__main__":
    main()

