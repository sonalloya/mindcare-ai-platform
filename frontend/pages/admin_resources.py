"""
pages/admin_resources.py — Admin Resource Management
"""

import streamlit as st
import pandas as pd
import session_manager as sm
from api_client import get_resources, create_resource, delete_resource, BACKEND_URL

def render():
    st.markdown("<h1 style='color:#38bdf8;'>📚 Resource Management</h1>", unsafe_allow_html=True)
    st.write("Upload and manage psychoeducational content for the platform.")

    user_id = sm.get_user_id()
    if not user_id:
        st.error("Unauthorized. Please log in.")
        st.stop()
        return

    # --- Add New Resource ---
    with st.expander("➕ Add New Resource", expanded=False):
        with st.form("add_resource_form", clear_on_submit=True):
            st.markdown("### Resource Details")
            title = st.text_input("Title *")
            description = st.text_area("Description")
            
            col1, col2 = st.columns(2)
            category = col1.selectbox("Category", [
                "Stress Management", "Anxiety Support", "Emotional Wellness", 
                "Academic Success", "Relaxation", "Motivation", "Other"
            ])
            resource_type = col2.selectbox("Type", ["Article", "PDF", "Video", "Audio", "External Link"])
            language = st.selectbox("Language", ["English", "Spanish", "French", "Other"])
            
            st.markdown("### Files & Links")
            st.info("Upload a file OR provide an external link. If both are provided, the file takes precedence.")
            
            uploaded_file = st.file_uploader("Upload Resource File (PDF, MP4, MP3)", type=['pdf', 'mp4', 'mp3', 'wav', 'mov'])
            resource_url = st.text_input("Or External Link (URL)")
            
            thumbnail_file = st.file_uploader("Upload Thumbnail Image (Optional)", type=['jpg', 'jpeg', 'png'])
            
            submit = st.form_submit_button("Upload Resource", use_container_width=True)
            
            if submit:
                if not title.strip():
                    st.error("Title is required.")
                elif not uploaded_file and not resource_url.strip():
                    st.error("You must provide either a file or an external link.")
                else:
                    with st.spinner("Uploading resource..."):
                        data = {
                            "title": title.strip(),
                            "description": description.strip(),
                            "category": category,
                            "resource_type": resource_type,
                            "language": language,
                            "resource_url": resource_url.strip()
                        }
                        files = {}
                        if uploaded_file:
                            files["file"] = (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                        if thumbnail_file:
                            files["thumbnail"] = (thumbnail_file.name, thumbnail_file.getvalue(), thumbnail_file.type)
                            
                        res = create_resource(data, files)
                        
                    if res.get("success"):
                        st.success("Resource added successfully!")
                        st.rerun()
                    else:
                        st.error(f"Failed: {res.get('message')}")

    st.markdown("---")
    st.markdown("### 📋 Existing Resources")
    
    with st.spinner("Loading resources..."):
        res = get_resources()
        
    if not res.get("success"):
        st.error("Failed to load resources.")
        return
        
    resources = res.get("resources", [])
    if not resources:
        st.info("No resources found. Add one above.")
        return
        
    df = pd.DataFrame(resources)
    
    # Simple list with delete buttons
    for _, row in df.iterrows():
        with st.container():
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"**{row['title']}** ({row['resource_type']}) - {row['category']}")
                st.caption(f"Added: {row['created_at']}")
            with col2:
                if st.button("🗑️ Delete", key=f"del_{row['id']}"):
                    if delete_resource(row['id']).get('success'):
                        st.rerun()
            st.divider()
