"""
pages/counseling.py — Student Counseling Appointment Booking
"""

import streamlit as st
from datetime import date, time
from api_client import get_counselors, book_appointment, get_student_appointments

def render():
    st.markdown("<h1 style='color:#38bdf8;'>📅 Counseling Appointments</h1>", unsafe_allow_html=True)
    st.write("Book a 1-on-1 session with our certified mental health counselors.")

    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("You must be logged in to book an appointment.")
        return

    # --- Fetch Counselors ---
    with st.spinner("Loading counselors..."):
        res = get_counselors()
    
    counselors = []
    if res.get("success"):
        counselors = res.get("counselors", [])
    else:
        st.error("Failed to load counselors. Please try again later.")

    # --- Booking Form ---
    with st.expander("📝 Book New Appointment", expanded=True):
        if not counselors:
            st.info("No counselors are available at the moment.")
        else:
            with st.form("booking_form"):
                counselor_options = {f"{c['name']} ({c['specialization']})": c['user_id'] for c in counselors}
                selected_counselor_name = st.selectbox("Select Counselor", options=list(counselor_options.keys()))
                
                col1, col2 = st.columns(2)
                with col1:
                    appt_date = st.date_input("Date", min_value=date.today())
                with col2:
                    appt_time = st.time_input("Time", value=time(10, 0), help="Use 24-hour format (e.g., 14:30 for 2:30 PM)")
                    
                reason = st.text_area("Reason for visit (optional)", max_chars=200)
                
                submit = st.form_submit_button("Request Appointment", type="primary")
                
                if submit:
                    counselor_id = counselor_options[selected_counselor_name]
                    book_res = book_appointment(
                        student_id=user_id,
                        counselor_id=counselor_id,
                        date=appt_date.strftime("%Y-%m-%d"),
                        time=appt_time.strftime("%H:%M"),
                        reason=reason
                    )
                    if book_res.get("success"):
                        st.success(book_res.get("message"))
                    else:
                        st.error(book_res.get("message"))

    st.markdown("---")
    
    # --- Upcoming Appointments ---
    st.markdown("### 🗓️ My Appointments")
    apps_res = get_student_appointments(user_id)
    if apps_res.get("success"):
        apps = apps_res.get("appointments", [])
        if not apps:
            st.info("You have no appointments.")
        else:
            for app in apps:
                status_lower = app['status'].lower()
                badge_class = "status-info"
                if status_lower == "accepted": badge_class = "status-success"
                elif status_lower == "rejected": badge_class = "status-danger"
                elif status_lower == "rescheduled": badge_class = "status-warning"
                
                st.markdown(f"""<div style="background:#131A2A; padding:20px; border-radius:12px; margin-bottom:12px; border:1px solid #1E293B; box-shadow:0 2px 8px rgba(0,0,0,0.1);"><div style="display:flex; justify-content:space-between; margin-bottom:8px; align-items:center;"><strong style="font-size:1.15rem; color:#F8FAFC;">With {app['counselor_name']}</strong><span class="status-badge {badge_class}">{app['status']}</span></div><div style="color:#94A3B8; font-size:0.95rem;"><span style="display:inline-block; margin-right:15px;">📅 {app['appointment_date']}</span><span>⏰ {app['appointment_time']}</span></div><div style="margin-top:12px; padding-top:12px; border-top:1px dashed #1E293B; color:#cbd5e1; font-size:0.95rem;"><i>"{app['reason'] or 'No reason provided.'}"</i></div></div>""", unsafe_allow_html=True)
    else:
        st.error("Failed to load appointments.")
