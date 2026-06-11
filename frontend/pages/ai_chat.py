"""
pages/ai_chat.py — AI Support Chat interface.

Phase 4: Full ChatGPT-style UI connected to Gemini API backend.
Includes session sidebar, chat history, and crisis detection handling.
"""

import streamlit as st
import api_client
import session_manager as sm

def render():
    """Render the AI Chat interface."""
    user_id = sm.get_user_id()
    if not user_id:
        st.error("Please log in to use the AI chat.")
        return

    # -----------------------------------------------------------------------
    # State Management
    # -----------------------------------------------------------------------
    if "chat_session_id" not in st.session_state:
        st.session_state.chat_session_id = None
        
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # -----------------------------------------------------------------------
    # Sidebar: Session History
    # -----------------------------------------------------------------------
    with st.sidebar:
        st.markdown('<h3 style="color:#5B8DEF; margin-top:2rem;">💬 Conversations</h3>', unsafe_allow_html=True)
        
        # New Chat Button
        if st.button("➕ New Chat", use_container_width=True, key="new_chat_btn"):
            with st.spinner("Creating..."):
                res = api_client.create_chat_session(user_id)
                if res.get("success"):
                    st.session_state.chat_session_id = res["session_id"]
                    st.session_state.chat_messages = []
                    st.rerun()
                else:
                    st.error("Failed to create chat.")

        st.markdown('<hr style="border-color:#1E293B; margin:1rem 0;">', unsafe_allow_html=True)

        # List Existing Sessions
        sessions_res = api_client.get_chat_sessions(user_id)
        if sessions_res.get("success"):
            sessions = sessions_res["sessions"]
            if not sessions:
                st.markdown("<div style='color:#64748b; font-size:0.85rem; text-align:center;'>No conversations yet.</div>", unsafe_allow_html=True)
            else:
                for s in sessions:
                    s_id = s["id"]
                    s_title = s.get("title", f"Chat #{s_id}")
                    # Highlight active session
                    btn_type = "primary" if s_id == st.session_state.chat_session_id else "secondary"
                    
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if st.button(f"🗨️ {s_title}", key=f"sel_{s_id}", use_container_width=True, type=btn_type):
                            st.session_state.chat_session_id = s_id
                            # Load history
                            hist_res = api_client.get_chat_messages(s_id)
                            if hist_res.get("success"):
                                st.session_state.chat_messages = hist_res["messages"]
                            st.rerun()
                    with col2:
                        if st.button("🗑️", key=f"del_{s_id}"):
                            api_client.delete_chat_session(s_id, user_id)
                            if st.session_state.chat_session_id == s_id:
                                st.session_state.chat_session_id = None
                                st.session_state.chat_messages = []
                            st.rerun()

    # -----------------------------------------------------------------------
    # Main Chat Area
    # -----------------------------------------------------------------------
    
    # Header
    st.markdown("""<div style="margin-bottom:1.5rem; border-bottom:1px solid #1E293B; padding-bottom:1rem; display:flex; align-items:center; gap:1rem;"><div style="font-size:2.5rem; background:linear-gradient(135deg,#5B8DEF,#8B5CF6); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">🧠</div><div><h2 style="margin:0; font-size:1.6rem; color:#F8FAFC;">MindCare AI</h2><div style="color:#22C55E; font-size:0.85rem; font-weight:600;">Always here to listen.</div></div></div>""", unsafe_allow_html=True)

    # Display Chat History
    chat_container = st.container(height=500, border=False)
    
    with chat_container:
        if not st.session_state.chat_session_id and not st.session_state.chat_messages:
            # Empty state
            st.markdown("""<div style="text-align:center; padding:4rem 2rem;"><div style="font-size:4rem; margin-bottom:1rem;">👋</div><h3 style="color:#f1f5f9; margin-bottom:0.5rem;">Hello! I'm MindCare AI.</h3><p style="color:#94a3b8; max-width:500px; margin:0 auto;"> I'm here to support your mental wellness. You can talk to me about academic stress, burnout, anxiety, or just vent about your day. <br><br><span style="font-size:0.8rem; color:#64748b;">Note: I am an AI, not a therapist. If you are in crisis, please seek professional help.</span></p></div>""", unsafe_allow_html=True)
        else:
            for msg in st.session_state.chat_messages:
                role = msg["role"]
                avatar = "👤" if role == "user" else "🧠"
                # Map internal role names to Streamlit's expected names
                st_role = "user" if role == "user" else "assistant"
                with st.chat_message(st_role, avatar=avatar):
                    st.markdown(msg["content"])

    # -----------------------------------------------------------------------
    # Chat Input
    # -----------------------------------------------------------------------
    if prompt := st.chat_input("Type your message here..."):
        # Display user message immediately
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with chat_container:
            with st.chat_message("user", avatar="👤"):
                st.markdown(prompt)
                
        # Call API
        with chat_container:
            with st.chat_message("assistant", avatar="🧠"):
                with st.spinner("Thinking..."):
                    res = api_client.send_chat_message(
                        user_id=user_id,
                        session_id=st.session_state.chat_session_id,
                        message=prompt
                    )
                    
                if res.get("success"):
                    # Update session ID if it was created on the fly
                    if not st.session_state.chat_session_id:
                        st.session_state.chat_session_id = res["session_id"]
                        
                    response_text = res["response"]
                    st.markdown(response_text)
                    st.session_state.chat_messages.append({"role": "ai", "content": response_text})
                else:
                    err_msg = res.get("message", "An error occurred.")
                    st.error(f"❌ {err_msg}")
                    # Remove the user message from state so they can try again if they want, 
                    # or keep it and let them know it failed. We'll just leave it for now.
