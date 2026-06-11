"""
pages/counselor_dashboard.py — Unified Counselor Appointment Management
"""

import streamlit as st
import session_manager as sm
from api_client import get_counselor_appointments, update_appointment_status

def _render_appointment_card(app: dict, user_id: int, show_actions: bool = False):
    status_lower = app['status'].lower()
    badge_class = "status-info"
    if status_lower == "accepted": badge_class = "status-success"
    elif status_lower == "rejected": badge_class = "status-danger"
    elif status_lower == "rescheduled": badge_class = "status-warning"
    
    st.markdown(f"""<div style="background:#131A2A; padding:20px; border-radius:12px; border:1px solid #1E293B; margin-bottom:12px; box-shadow:0 2px 8px rgba(0,0,0,0.1);"><div style="display:flex; justify-content:space-between; align-items:center;"><div style="font-weight:700; color:#F8FAFC; font-size:1.15rem;"> {app['student_name']} </div><span class="status-badge {badge_class}">{app['status']}</span></div><div style="color:#94A3B8; font-size:0.95rem; margin-top:8px;"><span style="display:inline-block; margin-right:15px;">📅 {app['appointment_date']}</span><span>⏰ {app['appointment_time']}</span></div><div style="margin-top:12px; padding-top:12px; border-top:1px dashed #1E293B;"><span style="color:#64748B; font-size:0.85rem; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;">Reason</span><div style="color:#F8FAFC; font-size:0.95rem; margin-top:4px;">{app['reason'] or 'No reason provided.'}</div></div></div>""", unsafe_allow_html=True)
    
    if show_actions:
        col1, col2, col3, _ = st.columns([1, 1, 1, 1])
        with col1:
            if st.button("✅ Accept", key=f"acc_{app['id']}", use_container_width=True):
                res = update_appointment_status(app['id'], user_id, "Accepted")
                if res.get('success'): st.rerun()
        with col2:
            if st.button("🔄 Reschedule", key=f"res_{app['id']}", use_container_width=True):
                res = update_appointment_status(app['id'], user_id, "Rescheduled")
                if res.get('success'): st.rerun()
        with col3:
            if st.button("❌ Reject", key=f"rej_{app['id']}", use_container_width=True):
                res = update_appointment_status(app['id'], user_id, "Rejected")
                if res.get('success'): st.rerun()

def render():
    st.markdown("<h1 style='color:#38bdf8;'>📅 Appointments & Requests</h1>", unsafe_allow_html=True)
    st.write("Manage your upcoming appointments and incoming student requests in one place.")

    user_id = sm.get_user_id()
    if not user_id:
        st.error("Unauthorized. Please log in.")
        return

    # --- Fetch Appointments ---
    with st.spinner("Loading appointments..."):
        res = get_counselor_appointments(user_id)
        
    if not res.get("success"):
        st.error("Failed to load appointments.")
        return
        
    apps = res.get("appointments", [])
    
    pending_apps = [a for a in apps if a['status'] == 'Pending']
    accepted_apps = [a for a in apps if a['status'] == 'Accepted']
    rescheduled_apps = [a for a in apps if a['status'] == 'Rescheduled']
    rejected_apps = [a for a in apps if a['status'] == 'Rejected']
    
    # 1. Dashboard Metrics
    st.markdown("### 📊 Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pending Requests", len(pending_apps))
    col2.metric("Accepted Sessions", len(accepted_apps))
    col3.metric("Rescheduled", len(rescheduled_apps))
    col4.metric("Rejected", len(rejected_apps))
    
    st.markdown("---")
    
    # 2. Pending Requests
    st.markdown("<h3 style='color:#fbbf24;'>⏳ Pending Requests</h3>", unsafe_allow_html=True)
    if not pending_apps:
        st.info("You have no pending requests.")
    else:
        for app in pending_apps:
            _render_appointment_card(app, user_id, show_actions=True)
            
    st.markdown("---")

    # 3. Accepted Appointments
    st.markdown("<h3 style='color:#4ade80;'>✅ Accepted Appointments</h3>", unsafe_allow_html=True)
    if not accepted_apps:
        st.info("No accepted appointments.")
    else:
        for app in accepted_apps:
            _render_appointment_card(app, user_id, show_actions=False)

    st.markdown("---")
    
    # 4. Rescheduled Appointments
    st.markdown("<h3 style='color:#a78bfa;'>🔄 Rescheduled Appointments</h3>", unsafe_allow_html=True)
    if not rescheduled_apps:
        st.info("No rescheduled appointments.")
    else:
        for app in rescheduled_apps:
            _render_appointment_card(app, user_id, show_actions=False)

    st.markdown("---")
    
    # 5. Rejected Appointments
    st.markdown("<h3 style='color:#f87171;'>❌ Rejected Appointments</h3>", unsafe_allow_html=True)
    if not rejected_apps:
        st.info("No rejected appointments.")
    else:
        for app in rejected_apps:
            _render_appointment_card(app, user_id, show_actions=False)
