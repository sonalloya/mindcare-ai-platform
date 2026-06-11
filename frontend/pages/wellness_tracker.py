"""
pages/wellness_tracker.py — Wellness Tracker placeholder page.

Phase 3: Professional placeholder layout.
Phase 4: Will support daily mood logging and trend visualisation.
"""

import streamlit as st


def render():
    """Render the Wellness Tracker placeholder page."""

    st.markdown("""<div class="placeholder-hero" style="background:linear-gradient(135deg,#0f1f2e,#1a2f1a);"><div class="ph-icon">💚</div><h1 class="ph-title">Wellness Tracker</h1><p class="ph-subtitle"> Log your daily mood, track emotional patterns, and gain personalised insights into your mental wellness journey over time. </p><span class="ph-badge" style="background:rgba(45,212,191,0.2); color:#2dd4bf; border-color:rgba(45,212,191,0.3);">Coming in Phase 4</span></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    features = [
        ("😊", "Daily Mood Logging",   "Log how you feel each day with a simple 1–10 scale and notes."),
        ("📈", "Trend Analysis",       "Visualise your emotional patterns over days, weeks, and months."),
        ("💡", "Personalised Insights","Receive AI-generated suggestions based on your wellness data."),
    ]
    for col, (icon, title, desc) in zip([col1, col2, col3], features):
        with col:
            st.markdown(f"""<div class="ph-feature-card"><div style="font-size:2rem; margin-bottom:0.6rem;">{icon}</div><div style="font-weight:700; color:#f1f5f9; margin-bottom:0.4rem;">{title}</div><div style="font-size:0.84rem; color:#94a3b8; line-height:1.6;">{desc}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Mood scale preview (purely visual)
    st.markdown('<h3 class="section-heading">😶 Mood Scale Preview</h3>', unsafe_allow_html=True)
    mood_cols = st.columns(10)
    emojis = ["😢","😞","😟","😐","🙂","😊","😁","😄","🌟","🤩"]
    colors = ["#ef4444","#f97316","#eab308","#84cc16","#22c55e",
              "#10b981","#06b6d4","#3b82f6","#8b5cf6","#ec4899"]
    for col, emoji, color, num in zip(mood_cols, emojis, colors, range(1,11)):
        with col:
            st.markdown(f"""<div style="text-align:center; padding:0.4rem 0.2rem; border-radius:10px; cursor:default; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06);"><div style="font-size:1.5rem;">{emoji}</div><div style="font-size:0.7rem; color:{color}; font-weight:700; margin-top:0.2rem;">{num}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""<div class="coming-soon-panel"><div style="font-size:1.5rem; margin-bottom:0.5rem;">🚧</div><h3 style="color:#2dd4bf; margin:0 0 0.5rem;">This module will be implemented in a future phase.</h3><p style="color:#64748b; font-size:0.88rem; margin:0;"> The Wellness Tracker is planned for Phase 4 and will include daily mood logging, trend charts, and AI-powered insights. </p></div>""", unsafe_allow_html=True)
