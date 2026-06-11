"""
pages/home.py — Home page for the Mental Health Support System.

Displays the platform overview, mission statement, and feature highlights.
This page is rendered by streamlit_app.py when the user selects "Home"
from the sidebar navigation.
"""

import streamlit as st

def render():
    """Render the Home page content."""

    # -----------------------------------------------------------------------
    # Hero Section
    # -----------------------------------------------------------------------
    st.write("")
    st.markdown(
        "<h1 style='text-align: center; font-size: 3.2rem; font-weight: 800; padding-bottom: 0.5rem; "
        "background: linear-gradient(135deg, #a855f7 0%, #3b82f6 100%); "
        "-webkit-background-clip: text; -webkit-text-fill-color: transparent;'> "
        "🧠 MindCare Platform</h1>", 
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align: center; font-size: 1.25rem; color: #94A3B8; max-width: 800px; margin: 0 auto; line-height: 1.6;'>"
        "A student wellness platform providing emotional support, mental health resources, counseling access, and wellness insights."
        "</p>", 
        unsafe_allow_html=True
    )

    st.write("")
    st.write("")

    # -----------------------------------------------------------------------
    # Welcome Message
    # -----------------------------------------------------------------------
    st.header("👋 Welcome")
    st.markdown(
        "We're glad you're here. This platform is built to support students and young adults on their mental wellness journey — "
        "providing a safe, confidential, and caring digital space."
    )
    st.markdown(
        "Whether you're looking for self-help resources, mood tracking, or access to professional counselors, this system grows with you."
    )

    st.write("")
    st.write("")

    # -----------------------------------------------------------------------
    # Feature Cards
    # -----------------------------------------------------------------------
    st.subheader("✨ Platform Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("## 😊")
            st.markdown("**Mood Tracking**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Log your daily emotions and spot wellness trends over time.</span>", unsafe_allow_html=True)

    with col2:
        with st.container(border=True):
            st.markdown("## 💬")
            st.markdown("**AI Support Chat**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Talk to our empathetic AI assistant powered by Gemini.</span>", unsafe_allow_html=True)

    with col3:
        with st.container(border=True):
            st.markdown("## 📅")
            st.markdown("**Counseling Sessions**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Book and manage sessions with certified counselors.</span>", unsafe_allow_html=True)

    st.write("")

    col4, col5, col6 = st.columns(3)

    with col4:
        with st.container(border=True):
            st.markdown("## 📚")
            st.markdown("**Resource Hub**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Curated articles, videos, and exercises for mental wellness.</span>", unsafe_allow_html=True)

    with col5:
        with st.container(border=True):
            st.markdown("## 👥")
            st.markdown("**Peer Support**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Connect with a moderated community that understands you.</span>", unsafe_allow_html=True)

    with col6:
        with st.container(border=True):
            st.markdown("## 📊")
            st.markdown("**Wellness Analytics**")
            st.markdown("<span style='color: #94A3B8; font-size: 0.9rem;'>Visual insights into your mental health journey over time.</span>", unsafe_allow_html=True)
