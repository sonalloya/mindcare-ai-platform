"""
pages/appointments.py — Counselor: Upcoming Appointments placeholder.
pages/student_requests.py — Counselor: Student Requests placeholder.
pages/reports.py — Counselor: Wellness Reports placeholder.
pages/user_management.py — Admin: User Management placeholder.
pages/analytics.py — Admin: Analytics placeholder.
pages/system_settings.py — Admin: System Settings placeholder.

All in one file for the counselor/admin role-specific pages.
Each role-specific page is a function: render_{page}()
This module is imported and called by streamlit_app.py.
"""

import streamlit as st
import pandas as pd
import session_manager as sm
from api_client import get_all_users, add_counselor, delete_counselor


# ---------------------------------------------------------------------------
# Shared placeholder renderer
# ---------------------------------------------------------------------------

def _render_placeholder(
    icon: str,
    title: str,
    subtitle: str,
    features: list[tuple],
    phase: str,
    accent_color: str = "#5B8DEF",
    bg_gradient: str = "linear-gradient(135deg, #131A2A, #0E1428)",
):
    badge_bg = f"rgba(91, 141, 239, 0.15)"
    st.markdown(f'<div class="placeholder-hero" style="background:{bg_gradient};"><div class="ph-icon">{icon}</div><h1 class="ph-title">{title}</h1><p class="ph-subtitle">{subtitle}</p><span class="ph-badge" style="background:{badge_bg}; color:{accent_color}; border-color:rgba(91, 141, 239, 0.3);">Coming in {phase}</span></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    cols = st.columns(len(features))
    for col, (f_icon, f_title, f_desc) in zip(cols, features):
        with col:
            st.markdown(f'<div class="ph-feature-card"><div style="font-size:2rem; margin-bottom:0.6rem;">{f_icon}</div><div style="font-weight:700; color:#f1f5f9; margin-bottom:0.4rem;">{f_title}</div><div style="font-size:0.84rem; color:#94a3b8; line-height:1.6;">{f_desc}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="coming-soon-panel"><div style="font-size:1.5rem; margin-bottom:0.5rem;">🚧</div><h3 style="color:{accent_color}; margin:0 0 0.5rem;">This module will be implemented in a future phase.</h3><p style="color:#64748b; font-size:0.88rem; margin:0;">Full functionality is planned for {phase}. The structure and navigation are ready — data integration comes next.</p></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Counselor Pages
# ---------------------------------------------------------------------------

def render_appointments():
    _render_placeholder(
        icon="📅", title="Upcoming Appointments",
        subtitle="View and manage your scheduled counseling sessions with students.",
        features=[
            ("📋", "Session Queue",    "See all upcoming sessions sorted by date and priority."),
            ("✅", "Confirm / Cancel", "Accept or reschedule student appointment requests."),
            ("📝", "Session Notes",   "Add private notes before and after each session."),
        ],
        phase="Phase 4", accent_color="#22C55E",
        bg_gradient="linear-gradient(135deg,#0E1428,#131A2A)",
    )


def render_student_requests():
    _render_placeholder(
        icon="🎓", title="Student Requests",
        subtitle="Review and respond to incoming counseling requests from students.",
        features=[
            ("📩", "New Requests",     "See pending requests awaiting your response."),
            ("🔍", "Student Profiles", "Review student background and wellness history."),
            ("📤", "Quick Response",   "Accept, redirect, or send a supportive message."),
        ],
        phase="Phase 4", accent_color="#5B8DEF",
        bg_gradient="linear-gradient(135deg,#131A2A,#0E1428)",
    )


def render_reports():
    _render_placeholder(
        icon="📊", title="Wellness Reports",
        subtitle="Access aggregated wellness data and student progress reports.",
        features=[
            ("📈", "Trend Reports",    "Track overall wellness trends across your student group."),
            ("📄", "Session Summaries","Export session summaries for professional record keeping."),
            ("🔒", "Privacy First",    "All reports comply with data protection regulations."),
        ],
        phase="Phase 5", accent_color="#F59E0B",
        bg_gradient="linear-gradient(135deg,#131A2A,#0E1428)",
    )


# ---------------------------------------------------------------------------
# Admin Pages
# ---------------------------------------------------------------------------

def render_user_management():
    st.markdown("<h1 style='color:#8B5CF6;'>👥 User Management</h1>", unsafe_allow_html=True)

    if sm.get_user_role() != "admin":
        st.error("Unauthorized. Admin access required.")
        return

    # Fetch users
    res = get_all_users()
    if not res.get("success"):
        st.error("Failed to load users.")
        return
        
    users = res.get("users", [])
    df = pd.DataFrame(users)

    # 1. User Statistics
    st.markdown("### 📊 Platform Users")
    if not df.empty:
        total = len(df)
        students = len(df[df['role'] == 'student'])
        counselors = len(df[df['role'] == 'counselor'])
        admins = len(df[df['role'] == 'admin'])
    else:
        total = students = counselors = admins = 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Users", total)
    col2.metric("Students", students)
    col3.metric("Counselors", counselors)
    col4.metric("Admins", admins)

    st.markdown("---")

    # 2. Search & Filters
    st.markdown("### 🔍 Search & Filter")
    f_col1, f_col2 = st.columns([1, 2])
    with f_col1:
        role_filter = st.selectbox("Filter by Role", ["All Users", "Students", "Counselors", "Admins"])
    with f_col2:
        search_term = st.text_input("Search by Name or Email", "").lower()

    # Apply filters
    filtered_df = df.copy()
    if not filtered_df.empty:
        if role_filter != "All Users":
            r = role_filter[:-1].lower()  # e.g. "Students" -> "student"
            filtered_df = filtered_df[filtered_df['role'] == r]
            
        if search_term:
            filtered_df = filtered_df[
                filtered_df['name'].str.lower().str.contains(search_term) |
                filtered_df['email'].str.lower().str.contains(search_term)
            ]

    # 3. User Table
    st.dataframe(
        filtered_df[['id', 'name', 'email', 'role', 'created_at']],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    # 4. Add Counselor Form
    st.markdown("### ➕ Add New Counselor")
    with st.form("add_counselor_form"):
        st.info("Creating an account here will automatically assign the 'Counselor' role.")
        c_name = st.text_input("Full Name")
        c_email = st.text_input("Email Address")
        c_pass = st.text_input("Temporary Password", type="password")
        c_spec = st.text_input("Specialization (e.g. Anxiety & Stress Management)")
        
        submitted = st.form_submit_button("Create Counselor Account")
        if submitted:
            if not c_name or not c_email or not c_pass or not c_spec:
                st.error("All fields are required.")
            elif len(c_pass) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                add_res = add_counselor(c_name, c_email, c_pass, c_spec)
                if add_res.get("success"):
                    st.success(add_res["message"])
                    st.rerun()
                else:
                    st.error(add_res.get("message", "Failed to create account."))

    st.markdown("---")

    # 5. Remove Counselor Feature
    st.markdown("### 🚫 Remove Counselor")
    st.warning("Deleting a counselor will permanently remove their account. Admin and Student accounts cannot be deleted here.")
    
    if not df.empty:
        counselor_df = df[df['role'] == 'counselor']
        if not counselor_df.empty:
            c_options = {f"{row['name']} ({row['email']})": row['id'] for _, row in counselor_df.iterrows()}
            selected_c = st.selectbox("Select Counselor to Delete", list(c_options.keys()))
            
            if st.button("Delete Counselor"):
                c_id = c_options[selected_c]
                del_res = delete_counselor(c_id)
                if del_res.get("success"):
                    st.success(del_res["message"])
                    st.rerun()
                else:
                    st.error(del_res.get("message", "Failed to delete account."))
        else:
            st.info("No active counselors to delete.")


def render_analytics():
    _render_placeholder(
        icon="📊", title="Analytics Dashboard",
        subtitle="Platform-wide insights — usage, engagement, and wellness trends.",
        features=[
            ("📉", "Usage Stats",      "Daily active users, page views, and session lengths."),
            ("💡", "Wellness Trends",  "Aggregated (anonymised) mood and wellness data."),
            ("📤", "Export Reports",   "Download data as CSV or PDF for institutional review."),
        ],
        phase="Phase 5", accent_color="#F59E0B",
        bg_gradient="linear-gradient(135deg,#131A2A,#0E1428)",
    )


def render_system_settings():
    _render_placeholder(
        icon="⚙️", title="System Settings",
        subtitle="Configure platform-wide settings, integrations, and security policies.",
        features=[
            ("🔧", "App Config",       "Manage feature flags, API keys, and environment variables."),
            ("🔒", "Security",         "Set password policies, session timeouts, and 2FA rules."),
            ("🔔", "Notifications",    "Configure email templates and push notification rules."),
        ],
        phase="Phase 5", accent_color="#94A3B8",
        bg_gradient="linear-gradient(135deg,#131A2A,#0E1428)",
    )
