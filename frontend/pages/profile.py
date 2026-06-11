"""
pages/profile.py — Enhanced User Profile page (Phase 3).

Improvements over Phase 2:
    - Avatar circle with role colour and initials
    - Edit Profile button (disabled, Phase 4 placeholder)
    - Clean two-column layout: avatar left, info cards right
    - Future features notice
"""

import streamlit as st
import api_client
import session_manager as sm


ROLE_CONFIG = {
    "student":   {"emoji": "🎓", "label": "Student",   "color": "#a78bfa", "gradient": "linear-gradient(135deg,#7c3aed,#a78bfa)"},
    "counselor": {"emoji": "🩺", "label": "Counselor", "color": "#2dd4bf", "gradient": "linear-gradient(135deg,#0891b2,#2dd4bf)"},
    "admin":     {"emoji": "⚙️",  "label": "Admin",     "color": "#fbbf24", "gradient": "linear-gradient(135deg,#b45309,#fbbf24)"},
}


def _get_initials(name: str) -> str:
    """Return up to 2 uppercase initials from a full name."""
    parts = name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return name[:2].upper() if name else "?"


def render():
    """Render the enhanced Profile page."""

    # -----------------------------------------------------------------------
    # Page Header
    # -----------------------------------------------------------------------
    st.markdown("""<div class="page-header"><div class="page-icon">👤</div><h1 class="page-title">My Profile</h1><p class="page-subtitle">Your account information and settings</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Fetch profile
    # -----------------------------------------------------------------------
    user_id = sm.get_user_id()
    user_data = None

    if user_id:
        result = api_client.get_user(user_id)
        if result.get("success"):
            user_data = result["user"]
        else:
            user_data = {
                "id": user_id,
                "name": sm.get_user_name(),
                "email": sm.get_user_email(),
                "role": sm.get_user_role(),
                "created_at": sm.get_created_at(),
            }
            st.warning("⚠️ Could not reach the backend. Showing cached session data.")
    else:
        st.error("No active session. Please log in.")
        return

    # -----------------------------------------------------------------------
    # Layout: Avatar column | Info column
    # -----------------------------------------------------------------------
    role_raw  = (user_data.get("role") or "student").lower()
    role_cfg  = ROLE_CONFIG.get(role_raw, ROLE_CONFIG["student"])
    name      = user_data.get("name", "Unknown")
    email     = user_data.get("email", "—")
    initials  = _get_initials(name)

    try:
        from datetime import datetime
        created_raw = str(user_data.get("created_at", "")).split(".")[0]
        dt = datetime.fromisoformat(created_raw)
        created_display = dt.strftime("%B %d, %Y  ·  %H:%M")
    except Exception:
        created_display = str(user_data.get("created_at", "—"))

    left_col, right_col = st.columns([1, 2], gap="large")

    # ---- Left: Avatar card ----
    with left_col:
        st.markdown(f"""<div style=" background:linear-gradient(160deg,#131A2A,#0E1428); border:1px solid #1E293B; border-radius:20px; padding:2.5rem 1.5rem; text-align:center; box-shadow:0 4px 24px rgba(0,0,0,0.4); "><!-- Avatar circle with initials --><div style=" width:100px; height:100px; border-radius:50%; background:{role_cfg['gradient']}; display:flex; align-items:center; justify-content:center; font-size:2.2rem; font-weight:800; color:#fff; margin:0 auto 1.2rem; box-shadow:0 0 28px rgba(91,141,239,0.45); border:3px solid rgba(255,255,255,0.12); ">{initials}</div><h2 style="font-size:1.3rem; font-weight:800; color:#f1f5f9; margin:0 0 0.4rem;"> {name} </h2><span style=" display:inline-block; background:rgba(91,141,239,0.2); color:{role_cfg['color']}; border:1px solid rgba(91,141,239,0.3); border-radius:20px; padding:0.25rem 1rem; font-size:0.78rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:1.5rem; ">{role_cfg['emoji']} {role_cfg['label']}</span><div style="color:#64748b; font-size:0.8rem; margin-top:0.5rem;"> Member since<br><strong style="color:#94a3b8;">{created_display.split('·')[0].strip()}</strong></div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Edit Profile button (disabled placeholder)
        st.button(
            "✏️  Edit Profile",
            key="edit_profile_btn",
            use_container_width=True,
            disabled=True,
            help="Profile editing will be available in Phase 4.",
        )
        st.markdown("""<p style="text-align:center; color:#64748b; font-size:0.74rem; margin-top:0.4rem;"> Editing available in Phase 4 </p>""", unsafe_allow_html=True)

    # ---- Right: Info cards ----
    with right_col:
        st.markdown('<h3 class="section-heading">📋 Account Details</h3>', unsafe_allow_html=True)

        info_items = [
            ("👤", "Full Name",       name),
            ("📧", "Email Address",   email),
            ("🎭", "Account Role",    role_cfg["label"]),
            ("📅", "Member Since",    created_display),
            ("🆔", "User ID",         f"#{user_data.get('id', '—')}"),
        ]

        for icon, label, value in info_items:
            st.markdown(f"""<div style=" background:#131A2A; border:1px solid #1E293B; border-radius:12px; padding:1rem 1.4rem; margin-bottom:0.75rem; display:flex; align-items:center; gap:1rem; transition:border-color 0.2s; "><div style="font-size:1.4rem; min-width:32px; text-align:center;">{icon}</div><div style="flex:1;"><div style="font-size:0.72rem; color:#64748b; font-weight:700; text-transform:uppercase; letter-spacing:0.07em; margin-bottom:0.15rem;"> {label} </div><div style="font-size:0.96rem; color:#f1f5f9; font-weight:500;">{value}</div></div></div>""", unsafe_allow_html=True)

        # Future feature notice
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div style=" background:rgba(91,141,239,0.06); border:1px dashed rgba(91,141,239,0.28); border-radius:12px; padding:1.2rem 1.5rem; "><div style="font-weight:700; color:#5B8DEF; margin-bottom:0.5rem; font-size:0.9rem;"> 🔮 Coming in Future Phases </div><div style="display:grid; grid-template-columns:1fr 1fr; gap:0.4rem;"><span style="color:#64748b; font-size:0.83rem;">✏️ Edit profile information</span><span style="color:#64748b; font-size:0.83rem;">🔒 Change password</span><span style="color:#64748b; font-size:0.83rem;">🖼️ Upload profile picture</span><span style="color:#64748b; font-size:0.83rem;">🔔 Notification preferences</span><span style="color:#64748b; font-size:0.83rem;">🌐 Privacy settings</span><span style="color:#64748b; font-size:0.83rem;">📊 Wellness summary</span></div></div>""", unsafe_allow_html=True)
