"""
pages/resources.py — Wellness Resources Page for Students
"""

import streamlit as st
import pandas as pd
import session_manager as sm
from api_client import get_resources, log_resource_view, BACKEND_URL

def render():
    st.markdown("<h1 style='color:#5B8DEF;'>📚 Wellness Resource Hub</h1>", unsafe_allow_html=True)
    st.write("A curated library of articles, videos, guided meditations, and exercises.")

    user_id = sm.get_user_id()
    if not user_id:
        st.error("Please log in to view resources.")
        return

    # --- Fetch Resources ---
    with st.spinner("Loading library..."):
        res = get_resources()
        
    if not res.get("success"):
        st.error("Failed to load resources.")
        return
        
    resources = res.get("resources", [])
    
    if not resources:
        st.info("No resources available at the moment. Please check back later.")
        return

    df = pd.DataFrame(resources)

    # --- Search and Filters ---
    col1, col2 = st.columns([2, 1])
    search_query = col1.text_input("🔍 Search Resources", placeholder="Search by title or description...")
    
    categories = ["All"] + sorted(list(df['category'].dropna().unique()))
    selected_category = col2.selectbox("Filter by Category", categories)
    
    # Filter DataFrame
    filtered_df = df.copy()
    if search_query:
        search_lower = search_query.lower()
        filtered_df = filtered_df[
            filtered_df['title'].str.lower().str.contains(search_lower) |
            filtered_df['description'].str.lower().str.contains(search_lower, na=False)
        ]
        
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['category'] == selected_category]

    st.markdown("---")
    
    if filtered_df.empty:
        st.warning("No resources match your search criteria.")
        return

    # --- Display Resource Cards ---
    # We will display them in a grid of 3 columns
    cols = st.columns(3)
    
    for index, row in filtered_df.iterrows():
        col = cols[index % 3]
        with col:
            st.markdown(f"""<div style="background:#131A2A; border:1px solid #1E293B; border-radius:12px; padding:20px; margin-bottom:20px; height: 100%; box-shadow: 0 4px 12px rgba(0,0,0,0.15);"><div style="font-size:0.75rem; color:#5B8DEF; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:8px;"> {row['category']} • {row['resource_type']} </div><h3 style="color:#F8FAFC; margin-top:0; margin-bottom:10px; font-size:1.2rem;">{row['title']}</h3><p style="color:#94A3B8; font-size:0.9rem; line-height:1.5; margin-bottom:15px; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden;"> {row['description'] or 'No description provided.'} </p></div>""", unsafe_allow_html=True)
            
            # Action logic
            if st.button(f"Open {row['resource_type']}", key=f"open_{row['id']}", use_container_width=True):
                # Log usage
                log_resource_view(row['id'], user_id)
                st.session_state[f"view_resource_{row['id']}"] = True
                
            # If opened, show content
            if st.session_state.get(f"view_resource_{row['id']}", False):
                url = row['resource_url']
                # If it's a relative URL, prepend BACKEND_URL
                if url.startswith("/api/uploads/"):
                    url = f"{BACKEND_URL}{url}"
                
                st.markdown("---")
                st.subheader(f"Viewing: {row['title']}")
                
                if row['resource_type'].lower() == 'video':
                    st.video(url)
                elif row['resource_type'].lower() == 'audio':
                    st.audio(url)
                else:
                    # PDF, Article, External Link
                    st.markdown(f"[Click here to access the resource]({url})")
                    if url.endswith(".pdf"):
                        # Attempt to embed PDF
                        st.markdown(f'<iframe src="{url}" width="100%" height="600px"></iframe>', unsafe_allow_html=True)
                        
                if st.button("Close Viewer", key=f"close_{row['id']}"):
                    st.session_state[f"view_resource_{row['id']}"] = False
                    st.rerun()

