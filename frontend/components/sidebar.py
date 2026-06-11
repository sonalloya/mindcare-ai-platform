"""
components/sidebar.py — Role-aware sidebar navigation component.

Renders the full sidebar: branding, user badge, role-specific nav menu,
and logout button.  Returns the currently active page name string.

Navigation maps (page name → used as routing key in streamlit_app.py):
    Guest:     Home | Login | Register
    Student:   Dashboard | Profile | AI Chat | Counseling | Resources |
               Community Forum | Wellness Tracker
    Counselor: Dashboard | Profile | Appointments | Student Requests | Reports
    Admin:     Dashboard | Profile | User Management | Analytics |
               Resources | Settings
"""

import streamlit as st
import session_manager as sm
import api_client

# ---------------------------------------------------------------------------
# Page name constants — single source of truth for all navigation strings
# ---------------------------------------------------------------------------
PAGE_HOME         = "🏠 Home"
PAGE_LOGIN        = "🔐 Login"
PAGE_REGISTER     = "🌱 Register"
PAGE_DASHBOARD    = "🏠 Dashboard"
PAGE_PROFILE      = "👤 Profile"
# Student
PAGE_AI_CHAT      = "💬 AI Chat"
PAGE_COUNSELING   = "📅 Counseling"
PAGE_RESOURCES    = "📚 Resources"
PAGE_COMMUNITY    = "👥 Community Forum"
# Counselor
PAGE_APPOINTMENTS = "📅 Appointments"
# Admin
PAGE_USER_MGMT    = "👥 User Management"
PAGE_ANALYTICS    = "📊 Analytics"
PAGE_ADM_RESOURCES= "📚 Resource Mgmt"

# Role → (colour, nav items list)
_ROLE_NAV = {
    "student": {
        "color":    "#a78bfa",
        "emoji":    "🎓",
        "label":    "Student",
        "core":     [PAGE_DASHBOARD, PAGE_PROFILE, PAGE_AI_CHAT],
        "modules":  [PAGE_COUNSELING, PAGE_RESOURCES, PAGE_COMMUNITY],
    },
    "counselor": {
        "color":    "#2dd4bf",
        "emoji":    "👩‍⚕️",
        "label":    "Counselor",
        "core":     [PAGE_DASHBOARD, PAGE_PROFILE],
        "modules":  [PAGE_APPOINTMENTS, PAGE_COMMUNITY],
    },
    "admin": {
        "color":    "#fbbf24",
        "emoji":    "⚙️",
        "label":    "Admin",
        "core":     [PAGE_DASHBOARD, PAGE_PROFILE, PAGE_USER_MGMT, PAGE_ANALYTICS],
        "modules":  [PAGE_ADM_RESOURCES, PAGE_COMMUNITY],
    },
}

_GUEST_NAV = [PAGE_HOME, PAGE_LOGIN, PAGE_REGISTER]


def _nav_radio(nav_options: list[str], pending_page: str | None) -> str:
    """
    Render a st.radio navigation widget.
    Honour programmatic navigation by pre-selecting the pending page.
    """
    default_idx = 0
    if pending_page and pending_page in nav_options:
        default_idx = nav_options.index(pending_page)

    # Persist active_page in session so it survives reruns
    _key = "sidebar_active_page"
    if _key not in st.session_state or (pending_page and pending_page in nav_options):
        st.session_state[_key] = nav_options[default_idx]

    selected = st.radio(
        "nav",
        nav_options,
        index=nav_options.index(st.session_state.get(_key, nav_options[0]))
            if st.session_state.get(_key) in nav_options else 0,
        label_visibility="collapsed",
        key="sidebar_radio",
    )
    st.session_state[_key] = selected
    return selected


def render_sidebar(pending_page: str | None = None) -> str:
    """
    Render the full sidebar and return the selected page name.

    Args:
        pending_page: Programmatic navigation target (from session_manager).

    Returns:
        The name of the currently active page.
    """
    logged_in = sm.is_logged_in()
    role      = (sm.get_user_role() or "student").lower()
    role_cfg  = _ROLE_NAV.get(role, _ROLE_NAV["student"])

    with st.sidebar:
        # ---- Branding ----
        st.markdown("""<div style="text-align:center; padding: 1.4rem 0 0.8rem;"><div style="font-size:2.6rem; margin-bottom:0.3rem;">🧠</div><div style="font-size:1.4rem; font-weight:800; background:linear-gradient(135deg,#5B8DEF,#8B5CF6); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;"> MindCare </div><div style="font-size:0.68rem; color:#64748B; letter-spacing:0.07em; margin-top:0.25rem;"> WELLNESS SaaS PLATFORM </div></div>""", unsafe_allow_html=True)

        st.markdown('<hr style="border-color:#1E293B; margin:0.6rem 0 0.8rem;">', unsafe_allow_html=True)

        # ---- User badge (authenticated) ----
        if logged_in:
            color = role_cfg["color"]
            st.markdown(f"""<div style=" background:#131A2A; border:1px solid #1E293B; border-radius:12px; padding:0.85rem 1rem; margin-bottom:1rem; display:flex; align-items:center; gap:0.85rem; box-shadow: 0 4px 12px rgba(0,0,0,0.15); "><div style=" width:42px; height:42px; border-radius:50%; background:linear-gradient(135deg,#5B8DEF,#8B5CF6); display:flex; align-items:center; justify-content:center; font-size:1.3rem; flex-shrink:0; ">{role_cfg['emoji']}</div><div style="overflow:hidden;"><div style="font-weight:700; color:#F8FAFC; font-size:0.9rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;"> {sm.get_user_name()} </div><div style="font-size:0.75rem; color:#94A3B8; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;"> {role_cfg['label']} </div></div></div>""", unsafe_allow_html=True)

        # ---- Navigation ----
        if logged_in:
            # Core pages
            st.markdown('<p class="nav-section-label">MAIN</p>', unsafe_allow_html=True)
            core_pages = role_cfg["core"]

            # Module pages
            st.markdown('<p class="nav-section-label">MODULES</p>', unsafe_allow_html=True)
            module_pages = role_cfg["modules"]

            all_pages = core_pages + module_pages
            selected = _nav_radio(all_pages, pending_page)

        else:
            selected = _nav_radio(_GUEST_NAV, pending_page)

        st.markdown('<hr style="border-color:#1E293B; margin:1rem 0;">', unsafe_allow_html=True)

        # ---- Logout (authenticated) ----
        if logged_in:
            st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
            if st.button("🚪 Sign Out", key="sb_logout_btn", use_container_width=True):
                with st.spinner("Signing out…"):
                    api_client.logout(user_id=sm.get_user_id())
                sm.clear_session()
                # Reset sidebar selection
                if "sidebar_active_page" in st.session_state:
                    del st.session_state["sidebar_active_page"]
                if "sidebar_radio" in st.session_state:
                    del st.session_state["sidebar_radio"]
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        # (Phase indicator removed)

        st.markdown("<br>", unsafe_allow_html=True)

        # ---- Backend status ----
        st.markdown("""<div style="background:rgba(34, 197, 94, 0.1); border:1px solid rgba(34, 197, 94, 0.2); border-radius:8px; padding:0.6rem 0.8rem; text-align:center; font-size:0.74rem; color:#22C55E;"> ⚡ Backend: <strong>Port 5000</strong><br><span style="color:#64748B;">python app.py</span></div>""", unsafe_allow_html=True)

    return selected
