"""
pages/admin_appointments.py — Admin view for all appointments
"""

import streamlit as st
import pandas as pd
import session_manager as sm
from api_client import get_all_appointments, get_counselors

def render():
    st.markdown("<h1 style='color:#38bdf8;'>🛠️ Admin: Appointments & Counselors</h1>", unsafe_allow_html=True)
    st.write("Platform-wide monitoring for appointments and counselor roster.")

    user_id = sm.get_user_id()
    if not user_id:
        st.error("Unauthorized. Please log in.")
        st.stop()
        return

    # --- Fetch Data ---
    with st.spinner("Loading platform data..."):
        c_res = get_counselors()
        counselors = c_res.get("counselors", []) if c_res.get("success") else []
        
        a_res = get_all_appointments()
        apps = a_res.get("appointments", []) if a_res.get("success") else []

    # --- Platform Analytics ---
    st.markdown("### 📊 Appointment Metrics")
    
    total = len(apps)
    accepted = len([a for a in apps if a['status'] == 'Accepted'])
    pending = len([a for a in apps if a['status'] == 'Pending'])
    rejected = len([a for a in apps if a['status'] == 'Rejected'])
    rescheduled = len([a for a in apps if a['status'] == 'Rescheduled'])
    
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total", total)
    col2.metric("Accepted", accepted)
    col3.metric("Pending", pending)
    col4.metric("Rescheduled", rescheduled)
    col5.metric("Rejected", rejected)

    st.markdown("---")

    # --- All Appointments ---
    st.markdown("### 📅 All Appointments Log")
    if not apps:
        st.info("No appointments exist in the system.")
    else:
        df = pd.DataFrame(apps)
        
        # Filters
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            status_filter = st.selectbox("Filter by Status", ["All", "Pending", "Accepted", "Rejected", "Rescheduled"])
        with col_f2:
            counselor_filter = st.selectbox("Filter by Counselor", ["All"] + list(df['counselor_name'].unique()))
        with col_f3:
            date_filter = st.text_input("Search by Date (YYYY-MM-DD)", "")
            
        filtered_df = df
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == status_filter]
        if counselor_filter != "All":
            filtered_df = filtered_df[filtered_df['counselor_name'] == counselor_filter]
        if date_filter:
            filtered_df = filtered_df[filtered_df['appointment_date'].str.contains(date_filter)]
            
        st.dataframe(
            filtered_df[['id', 'student_name', 'counselor_name', 'appointment_date', 'appointment_time', 'status']],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("---")
    
    # --- Counselor Roster ---
    st.markdown("### 👩‍⚕️ Counselor Roster")
    if counselors:
        df_c = pd.DataFrame(counselors)
        st.dataframe(df_c[['name', 'email', 'specialization', 'availability']], use_container_width=True, hide_index=True)
    else:
        st.info("No counselors registered.")
