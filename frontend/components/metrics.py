"""
components/metrics.py — Statistics widgets and notification area.

Provides reusable stat-card and notification components used by all
role-specific dashboards.  All values are placeholders in Phase 3 —
real data will come from backend APIs in later phases.
"""

import streamlit as st
from datetime import datetime


# ---------------------------------------------------------------------------
# Stat Card
# ---------------------------------------------------------------------------

def render_stat_card(icon: str, label: str, value: str, delta: str = "", color: str = "#a78bfa"):
    """
    Render a single statistics card.
    """
    with st.container(border=True):
        st.metric(label=f"{icon} {label}", value=value, delta=delta)


# ---------------------------------------------------------------------------
# Metrics Row — renders 4 stats across columns
# ---------------------------------------------------------------------------

def render_metrics_row(stats: list[dict]):
    """
    Render a horizontal row of up to 4 stat cards.

    Each dict in *stats*:
        icon, label, value, delta (optional), color (optional)
    """
    cols = st.columns(len(stats))
    for col, stat in zip(cols, stats):
        with col:
            render_stat_card(
                icon=stat.get("icon", "📊"),
                label=stat.get("label", ""),
                value=stat.get("value", "0"),
                delta=stat.get("delta", ""),
                color=stat.get("color", "#a78bfa"),
            )


# ---------------------------------------------------------------------------
# Notifications Area
# ---------------------------------------------------------------------------

def render_notifications(notifications: list[dict] = None):
    """
    Render the notifications panel.
    """
    st.subheader("🔔 Notifications")

    if not notifications:
        st.info("🎉 **All caught up!**\n\nNo pending notifications at this time.")
        return

    for notif in notifications:
        notif_type = notif.get("type", "info")
        icon = notif.get("icon", "ℹ️")
        message = notif.get("message", "")
        time = notif.get("time", "")

        display_text = f"**{icon} {message}**\n\n*{time}*"

        if notif_type == "warn":
            st.warning(display_text)
        elif notif_type == "alert":
            st.error(display_text)
        else:
            st.info(display_text)


# ---------------------------------------------------------------------------
# Date / Greeting Banner
# ---------------------------------------------------------------------------

def render_greeting_banner(name: str, role: str) -> str:
    """
    Build and render a time-aware greeting banner.

    Returns the greeting string for use in page titles.
    """
    hour = datetime.now().hour
    if 5 <= hour < 12:
        time_greeting = "Good morning"
        time_icon = "🌅"
    elif 12 <= hour < 17:
        time_greeting = "Good afternoon"
        time_icon = "☀️"
    elif 17 <= hour < 21:
        time_greeting = "Good evening"
        time_icon = "🌇"
    else:
        time_greeting = "Good night"
        time_icon = "🌙"

    today = datetime.now().strftime("%A, %B %d, %Y")

    role_messages = {
        "student":   "Your mental wellness matters. Take it one day at a time. 💙",
        "counselor": "Your support makes a real difference in students' lives. 🌟",
        "admin":     "Keeping the platform running smoothly for everyone. ⚡",
    }
    sub_message = role_messages.get(role.lower(), "Welcome to MindCare.")

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"## {time_icon} {time_greeting}, **{name}**!")
            st.markdown(sub_message)
        with col2:
            st.markdown(f"**Today**  \n{today}")

    return f"{time_greeting}, {name}"
