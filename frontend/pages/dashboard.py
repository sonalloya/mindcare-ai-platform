"""
pages/dashboard.py — Role-specific Dashboard Hub.

Phase 3: Central navigation hub for all three roles.
         Reads session state for user info; routes to placeholder pages.

Renders:
    render()              — dispatcher (checks role and calls sub-render)
    _student_dashboard()  — Student view
    _counselor_dashboard()— Counselor view
    _admin_dashboard()    — Admin view
"""

import streamlit as st
import session_manager as sm
import api_client
from components.metrics import render_metrics_row, render_notifications, render_greeting_banner
from components.dashboard_cards import render_card_grid
from components.sidebar import (
    PAGE_AI_CHAT, PAGE_COUNSELING, PAGE_RESOURCES,
    PAGE_COMMUNITY,
    PAGE_APPOINTMENTS,
    PAGE_USER_MGMT, PAGE_ANALYTICS, PAGE_ADM_RESOURCES,
    PAGE_PROFILE,
)


# ---------------------------------------------------------------------------
# Student Dashboard
# ---------------------------------------------------------------------------

def _student_dashboard(name: str):
    # Greeting banner
    render_greeting_banner(name, "student")
    st.write("")

    # Statistics row
    st.subheader("📊 My Wellness Stats")
    # Fetch actual analytics
    user_id = sm.get_user_id()
    chats, appts, res_views, posts = 0, 0, 0, 0
    if user_id:
        from api_client import get_student_analytics
        res = get_student_analytics(user_id)
        if res.get("success"):
            d = res["data"]
            chats = d.get("chats", 0)
            appts = d.get("appointments", 0)
            res_views = d.get("resources_viewed", 0)
            posts = d.get("forum_posts", 0)

    render_metrics_row([
        {"icon": "😊", "label": "Chats Started",       "value": str(chats),     "delta": "AI Support", "color": "#a78bfa"},
        {"icon": "📚", "label": "Resources Viewed",    "value": str(res_views), "delta": "Library",  "color": "#2dd4bf"},
        {"icon": "📅", "label": "Appointments Booked", "value": str(appts),     "delta": "Counseling","color": "#f472b6"},
        {"icon": "👥", "label": "Community Posts",     "value": str(posts),     "delta": "Forum", "color": "#fbbf24"},
    ])

    st.write("")

    # Module cards
    st.subheader("🚀 Your Modules")
    render_card_grid([
        {
            "icon": "💬", "title": "AI Support Chat",
            "description": "Talk to an empathetic AI assistant trained to support your mental wellness, anytime.",
            "button_label": "Open Chat", "page_target": PAGE_AI_CHAT,
        },
        {
            "icon": "📅", "title": "Counseling",
            "description": "Browse certified counselors and book a private one-on-one session.",
            "button_label": "Book Session", "page_target": PAGE_COUNSELING,
        },
        {
            "icon": "📚", "title": "Wellness Resources",
            "description": "Explore articles, guided meditations, and video workshops for mental well-being.",
            "button_label": "Browse Library", "page_target": PAGE_RESOURCES,
        },
        {
            "icon": "👥", "title": "Community Forum",
            "description": "Connect with peers in a safe, moderated space for mutual support.",
            "button_label": "Join Community", "page_target": PAGE_COMMUNITY,
        },
        {
            "icon": "👤", "title": "My Profile",
            "description": "View and manage your account details and personal information.",
            "button_label": "View Profile", "page_target": PAGE_PROFILE,
        },
    ], key_prefix="stu")

    # Notifications
    col_left, col_right = st.columns([2, 1])
    with col_left:
        _quick_tips()
    with col_right:
        # Fetch actual notifications from the backend
        user_id = sm.get_user_id()
        notifs_data = []
        if user_id:
            from api_client import get_notifications
            res = get_notifications(user_id)
            if res.get("success"):
                # Map backend notifications to UI format
                db_notifs = res.get("notifications", [])
                for n in db_notifs:
                    icon = "💬"
                    if "ACCEPTED" in n["message"]: icon = "✅"
                    elif "REJECTED" in n["message"]: icon = "❌"
                    elif "RESCHEDULED" in n["message"]: icon = "🔄"
                    elif "request" in n["message"].lower(): icon = "📅"
                    
                    notifs_data.append({
                        "icon": icon,
                        "message": n["message"],
                        "time": n["created_at"][:10], # Just date for now
                        "type": "info"
                    })
        render_notifications(notifs_data[:5]) # Show latest 5


# ---------------------------------------------------------------------------
# Counselor Dashboard
# ---------------------------------------------------------------------------

def _counselor_dashboard(name: str):
    render_greeting_banner(name, "counselor")
    st.write("")

    counselor_id = sm.get_user_id()
    tot_reqs, accepted = 0, 0
    mood_str = "None yet"
    if counselor_id:
        from api_client import get_counselor_analytics
        res = get_counselor_analytics(counselor_id)
        if res.get("success"):
            d = res["data"]
            tot_reqs = d.get("total_requests", 0)
            accepted = d.get("accepted_appointments", 0)
            moods = d.get("mood_distribution", {})
            if moods:
                top_mood = max(moods, key=moods.get)
                mood_str = f"Top: {top_mood}"

    st.subheader("📊 Counselor Overview")
    render_metrics_row([
        {"icon": "🎓", "label": "Total Requests",        "value": str(tot_reqs), "color": "#2dd4bf"},
        {"icon": "📅", "label": "Accepted Sessions",     "value": str(accepted), "color": "#a78bfa"},
        {"icon": "📊", "label": "Platform Mood Trend",   "value": mood_str,      "color": "#fbbf24"},
        {"icon": "⭐", "label": "Avg Rating",            "value": "4.9",         "color": "#f472b6"},
    ])

    st.write("")

    st.subheader("🚀 Counselor Modules")
    render_card_grid([
        {
            "icon": "📅", "title": "Appointments",
            "description": "View and manage all upcoming and past counseling sessions.",
            "button_label": "View Appointments", "page_target": PAGE_APPOINTMENTS,
        },
        {
            "icon": "👤", "title": "My Profile",
            "description": "Manage your professional profile and availability settings.",
            "button_label": "View Profile", "page_target": PAGE_PROFILE,
        },
    ], key_prefix="cou")

    col_left, col_right = st.columns([2, 1])
    with col_left:
        _counselor_tips()
    with col_right:
        user_id = sm.get_user_id()
        notifs_data = []
        if user_id:
            from api_client import get_notifications
            res = get_notifications(user_id)
            if res.get("success"):
                db_notifs = res.get("notifications", [])
                for n in db_notifs:
                    notifs_data.append({
                        "icon": "📅",
                        "message": n["message"],
                        "time": n["created_at"][:10],
                        "type": "info"
                    })
        
        if not notifs_data:
            notifs_data = [{"icon": "🎓", "message": "No new notifications.", "time": "Now", "type": "info"}]
            
        render_notifications(notifs_data[:5])


# ---------------------------------------------------------------------------
# Admin Dashboard
# ---------------------------------------------------------------------------

def _admin_dashboard(name: str):
    render_greeting_banner(name, "admin")
    st.write("")

    st.subheader("📊 Platform Overview")
    res = api_client.get_admin_analytics()
    if res and res.get("success"):
        totals = res.get("data", {}).get("totals", {})
        total_users = totals.get("students", 0) + totals.get("counselors", 0)
        active_sessions = totals.get("chat_sessions", 0)
        resources = totals.get("resources", 0)
    else:
        total_users = "—"
        active_sessions = "—"
        resources = "—"

    render_metrics_row([
        {"icon": "👥", "label": "Total Users",      "value": str(total_users), "color": "#fbbf24"},
        {"icon": "🟢", "label": "Active Sessions",  "value": str(active_sessions), "color": "#4ade80"},
        {"icon": "📚", "label": "Resources",         "value": str(resources), "color": "#2dd4bf"},
        {"icon": "💻", "label": "System Health",    "value": "OK", "color": "#a78bfa"},
    ])

    st.write("")

    st.subheader("🛠️ Admin Modules")
    render_card_grid([
        {
            "icon": "👥", "title": "User Management",
            "description": "Create, edit, and manage all user accounts and their roles.",
            "button_label": "Manage Users", "page_target": PAGE_USER_MGMT,
        },
        {
            "icon": "📊", "title": "Analytics Dashboard",
            "description": "Platform-wide usage metrics, wellness trends, and engagement data.",
            "button_label": "View Analytics", "page_target": PAGE_ANALYTICS,
        },
        {
            "icon": "📚", "title": "Resource Management",
            "description": "Add, edit, and curate the platform's wellness resource library.",
            "button_label": "Manage Resources", "page_target": PAGE_ADM_RESOURCES,
        },
        {
            "icon": "👤", "title": "My Profile",
            "description": "View and update your administrator profile and preferences.",
            "button_label": "View Profile", "page_target": PAGE_PROFILE,
        },
    ], key_prefix="adm")

    col_left, col_right = st.columns([2, 1])
    with col_left:
        _admin_checklist()
    with col_right:
        render_notifications([
            {"icon": "⚙️", "message": "System running normally.", "time": "Now", "type": "info"},
        ])


# ---------------------------------------------------------------------------
# Helper sub-sections
# ---------------------------------------------------------------------------

def _quick_tips():
    st.subheader("💡 Wellness Tips")
    tips = [
        ("🌬️", "Box Breathing",         "Inhale 4s → Hold 4s → Exhale 4s → Hold 4s. Repeat 3×."),
        ("🚶", "5-Minute Walk",         "A short walk outside can reset your mood and focus."),
        ("📓", "Gratitude Journal",     "Write 3 things you're grateful for every morning."),
        ("😴", "Sleep Hygiene",         "7–9 hours of quality sleep improves emotional regulation."),
    ]
    for icon, title, body in tips:
        with st.expander(f"{icon}  {title}"):
            st.markdown(body)


def _counselor_tips():
    st.subheader("📋 Quick Actions")
    items = [
        "📥  Check new student requests",
        "📅  Review tomorrow's appointments",
        "📝  Complete any pending session notes",
        "📊  Generate this week's wellness summary",
    ]
    for item in items:
        with st.container(border=True):
            st.markdown(f"**{item}**")


def _admin_checklist():
    st.subheader("🗂️ Admin Checklist")
    items = [
        "✅  Verify new counselor registrations",
        "📊  Review weekly platform analytics",
        "🔒  Check security logs",
        "📚  Approve submitted resources",
        "⚙️  Apply any pending system updates",
    ]
    for item in items:
        with st.container(border=True):
            st.markdown(f"**{item}**")


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def render():
    """Dispatch to the correct role dashboard."""
    name = sm.get_user_name() or "User"
    role = (sm.get_user_role() or "student").lower()

    if role == "counselor":
        _counselor_dashboard(name)
    elif role == "admin":
        _admin_dashboard(name)
    else:
        _student_dashboard(name)
