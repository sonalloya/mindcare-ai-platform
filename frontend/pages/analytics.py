"""
pages/analytics.py — Admin Analytics Center (Phase 8)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import session_manager as sm
from api_client import get_admin_analytics, get_analytics_export

def render():
    st.markdown("<h1 style='color:#fbbf24;'>📊 Mental Health Analytics</h1>", unsafe_allow_html=True)
    st.write("Aggregated institutional wellness data. All personal student identities and private conversations are completely hidden.")

    if sm.get_user_role() != "admin":
        st.error("Access Denied. Administrators only.")
        return

    # Fetch data
    with st.spinner("Compiling analytics data..."):
        res = get_admin_analytics()
        
    if not res.get("success"):
        st.error("Failed to load analytics.")
        return
        
    data = res["data"]
    totals = data["totals"]
    charts = data["charts"]

    # 1. KPI Row
    st.markdown("### System Totals")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Students", totals["students"])
    col2.metric("Counselors", totals["counselors"])
    col3.metric("Chat Sessions", totals["chat_sessions"])
    col4.metric("Appointments", totals["appointments"])
    col5.metric("Forum Posts", totals["forum_posts"])

    st.markdown("---")

    # Layout for charts
    row1_col1, row1_col2 = st.columns(2)

    # Chart 1: Mood Distribution (Pie Chart)
    with row1_col1:
        st.markdown("#### Mood Distribution")
        moods = charts["moods"]
        if moods:
            df_moods = pd.DataFrame(moods)
            fig_moods = px.pie(df_moods, values='value', names='name', hole=0.4,
                               color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_moods.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_moods, use_container_width=True)
        else:
            st.info("No mood data available.")

    # Chart 2: Appointment Status (Bar Chart)
    with row1_col2:
        st.markdown("#### Appointment Status")
        appts = charts["appointments"]
        if appts:
            df_appts = pd.DataFrame(appts)
            fig_appts = px.bar(df_appts, x='name', y='value', color='name',
                               labels={'name': 'Status', 'value': 'Count'},
                               color_discrete_sequence=px.colors.qualitative.Set2)
            fig_appts.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False)
            st.plotly_chart(fig_appts, use_container_width=True)
        else:
            st.info("No appointment data available.")

    st.markdown("---")
    row2_col1, row2_col2 = st.columns(2)

    # Chart 3: Resource Category Usage (Horizontal Bar)
    with row2_col1:
        st.markdown("#### Resource Category Views")
        resources = charts["resources"]
        if resources:
            df_res = pd.DataFrame(resources)
            fig_res = px.bar(df_res, x='value', y='name', orientation='h',
                             labels={'value': 'Total Views', 'name': 'Category'},
                             color_discrete_sequence=['#38bdf8'])
            fig_res.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_res, use_container_width=True)
        else:
            st.info("No resource data available.")

    # Chart 4: Forum Activity Breakdown
    with row2_col2:
        st.markdown("#### Community Forum Activity")
        forum = charts["forum"]
        if any(forum.values()):
            df_forum = pd.DataFrame([
                {"Activity": "Posts", "Count": forum["posts"]},
                {"Activity": "Comments", "Count": forum["comments"]},
                {"Activity": "Reactions", "Count": forum["reactions"]}
            ])
            fig_forum = px.bar(df_forum, x='Activity', y='Count', color='Activity',
                               color_discrete_sequence=px.colors.qualitative.Vivid)
            fig_forum.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False)
            st.plotly_chart(fig_forum, use_container_width=True)
        else:
            st.info("No forum activity yet.")

    st.markdown("---")

    # Chart 5: Monthly Platform Activity (Line Chart)
    st.markdown("#### Monthly Appointments Trend")
    monthly = charts["monthly"]
    if monthly:
        df_monthly = pd.DataFrame(monthly)
        fig_monthly = px.line(df_monthly, x='month', y='value', markers=True,
                              labels={'month': 'Month', 'value': 'Appointments'},
                              line_shape='spline')
        fig_monthly.update_layout(margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_monthly, use_container_width=True)
    else:
        st.info("No monthly trend data available.")

    st.markdown("---")

    # Reports Export Section
    st.markdown("### 📥 Generate Reports")
    st.write("Download anonymized summary data for offline analysis.")
    
    col_a, col_b = st.columns([1, 1])
    
    export_res = get_analytics_export()
    if export_res.get("success"):
        exp_data = export_res["data"]
        
        # Build CSV string for users
        df_users = pd.DataFrame(exp_data.get("users", []))
        if not df_users.empty:
            csv_users = df_users.to_csv(index=False).encode('utf-8')
            with col_a:
                st.download_button(
                    label="Download User Registrations (CSV)",
                    data=csv_users,
                    file_name='user_registrations_report.csv',
                    mime='text/csv',
                    use_container_width=True
                )
        
        df_appts_exp = pd.DataFrame(exp_data.get("appointments", []))
        if not df_appts_exp.empty:
            csv_appts = df_appts_exp.to_csv(index=False).encode('utf-8')
            with col_b:
                st.download_button(
                    label="Download Appointments Report (CSV)",
                    data=csv_appts,
                    file_name='appointments_report.csv',
                    mime='text/csv',
                    use_container_width=True
                )
    else:
        st.error("Unable to generate export data.")
