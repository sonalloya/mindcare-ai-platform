"""
pages/community.py — Community Support Forum (Phase 7)
"""

import streamlit as st
import session_manager as sm
from api_client import (
    get_forum_posts, create_forum_post, delete_forum_post,
    get_forum_comments, add_forum_comment, delete_forum_comment,
    toggle_forum_reaction
)

CATEGORIES = [
    "General Discussion", "Academic Stress", "Anxiety", 
    "Motivation", "Career Guidance", "Study Tips", "Mental Wellness"
]

def render():
    st.markdown("<h1 style='color:#38bdf8;'>👥 Community Forum</h1>", unsafe_allow_html=True)
    st.write("A safe, moderated space to connect with peers, share experiences, and find support.")

    user_id = sm.get_user_id()
    role = (sm.get_user_role() or "student").lower()
    
    if not user_id:
        st.error("Please log in to access the community forum.")
        return

    # --- Moderation Status Banner for Admins/Counselors ---
    if role in ["admin", "counselor"]:
        st.info(f"🛡️ **Moderator Mode:** You are viewing the forum as an {role.title()}. You have permissions to remove posts and comments.")

    # --- Create Post Modal/Expander ---
    with st.expander("📝 Create a New Post", expanded=False):
        with st.form("new_post_form", clear_on_submit=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                title = st.text_input("Title", max_chars=100)
            with col2:
                category = st.selectbox("Category", CATEGORIES)
                
            content = st.text_area("What's on your mind?", height=150)
            is_anonymous = st.checkbox("Post Anonymously", value=False, help="Hide your name from other students.")
            
            submit = st.form_submit_button("Post to Community", type="primary")
            
            if submit:
                if not title.strip() or not content.strip():
                    st.error("Title and content are required.")
                else:
                    with st.spinner("Posting..."):
                        res = create_forum_post(user_id, title, content, category, is_anonymous)
                    if res.get("success"):
                        st.success(res.get("message") or "Post created successfully!")
                        st.rerun()
                    else:
                        error_msg = res.get("message") or res.get("error") or "Unknown error occurred. Is the backend running?"
                        st.error(error_msg)

    st.markdown("---")

    # --- Filters ---
    col1, col2 = st.columns([1, 3])
    with col1:
        selected_cat = st.selectbox("Filter by Category", ["All"] + CATEGORIES)

    # --- Feed ---
    with st.spinner("Loading discussions..."):
        res = get_forum_posts(category=selected_cat)
        
    if not res.get("success"):
        st.error("Failed to load forum posts.")
        return
        
    posts = res.get("posts", [])
    if not posts:
        st.info("No posts found in this category. Be the first to start a discussion!")
        return

    for post in posts:
        # Determine author display
        author_display = post['author_name']
        if role in ["admin", "counselor"] and post['is_anonymous']:
            author_display += " (Anonymous)" # Mods can still see it's anon flag, though name might be wiped by backend.
            
        with st.container():
            st.markdown(f"""<div style="background:#131A2A; padding:1.5rem; border-radius:12px; border:1px solid #1E293B; margin-bottom:0.5rem; box-shadow: 0 4px 12px rgba(0,0,0,0.15);"><div style="display:flex; justify-content:space-between; margin-bottom:10px;"><span style="background:rgba(91, 141, 239, 0.15); color:#5B8DEF; padding:4px 12px; border-radius:20px; border:1px solid rgba(91,141,239,0.3); font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em;">{post['category']}</span><span style="color:#94A3B8; font-size:0.8rem;">{post['created_at']}</span></div><h3 style="margin-top:0.5rem; color:#F8FAFC; font-weight:700;">{post['title']}</h3><div style="color:#94A3B8; font-size:0.95rem; line-height:1.6; margin-bottom:15px; white-space: pre-wrap;">{post['content']}</div><div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid #1E293B; padding-top:10px;"><span style="color:#64748B; font-size:0.85rem; font-weight:600;">👤 {author_display}</span><span style="color:#64748B; font-size:0.85rem; font-weight:600;">💬 {post['comment_count']} Comments &nbsp; ❤️ {post['reaction_count']}</span></div></div>""", unsafe_allow_html=True)

            # Actions (Like, Delete)
            col_a, col_b, col_c = st.columns([1, 1, 4])
            with col_a:
                if st.button(f"❤️ Support", key=f"react_{post['id']}", use_container_width=True):
                    toggle_forum_reaction(post['id'], user_id, "support")
                    st.rerun()
            with col_b:
                if role in ["admin", "counselor"] or post['user_id'] == user_id:
                    if st.button("🗑️ Delete", key=f"del_{post['id']}", type="secondary", use_container_width=True):
                        delete_forum_post(post['id'])
                        st.success("Post deleted.")
                        st.rerun()
            
            # Comments section
            with st.expander("View / Add Comments"):
                comments_res = get_forum_comments(post['id'])
                comments = comments_res.get("comments", []) if comments_res.get("success") else []
                
                if comments:
                    for c in comments:
                        del_btn = ""
                        # If admin/counselor, or the commenter, show delete
                        can_delete = (role in ["admin", "counselor"] or c['user_id'] == user_id)
                        
                        st.markdown(f"""<div style="background:#0E1428; padding:12px 15px; border-radius:8px; margin-bottom:8px; border-left:3px solid #5B8DEF;"><div style="display:flex; justify-content:space-between; margin-bottom:5px;"><strong style="font-size:0.85rem; color:#94A3B8;">{c['author_name']}</strong><span style="font-size:0.75rem; color:#64748B;">{c['created_at']}</span></div><div style="color:#F8FAFC; font-size:0.9rem;">{c['content']}</div></div>""", unsafe_allow_html=True)
                        
                        if can_delete:
                            if st.button("Delete Comment", key=f"del_c_{c['id']}"):
                                delete_forum_comment(c['id'])
                                st.rerun()
                else:
                    st.write("No comments yet.")
                
                # Add comment form
                with st.form(f"comment_form_{post['id']}", clear_on_submit=True):
                    c_content = st.text_input("Write a comment...")
                    c_anon = st.checkbox("Comment Anonymously", key=f"anon_{post['id']}")
                    c_submit = st.form_submit_button("Post Comment")
                    
                    if c_submit and c_content.strip():
                        c_res = add_forum_comment(post['id'], user_id, c_content, c_anon)
                        if c_res.get("success"):
                            st.rerun()
                        else:
                            st.error(c_res.get("message"))
            
            st.markdown("<br>", unsafe_allow_html=True)

