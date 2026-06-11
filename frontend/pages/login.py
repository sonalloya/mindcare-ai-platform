"""
pages/login.py — Live Login page for the Mental Health Support System.

Phase 2: Connects to POST /api/login.
         Sets session state on success and navigates to the Dashboard.
"""

import streamlit as st
import api_client
import session_manager as sm


def render():
    """Render the Login page."""

    # -----------------------------------------------------------------------
    # Page Header
    # -----------------------------------------------------------------------
    st.markdown("""<div class="page-header"><div class="page-icon">🔐</div><h1 class="page-title">Welcome Back</h1><p class="page-subtitle">Sign in to your MindCare account</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Login Form
    # -----------------------------------------------------------------------
    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        with st.form("login_form", clear_on_submit=False):
            st.markdown('<p class="form-label">📧 Email Address</p>', unsafe_allow_html=True)
            email = st.text_input(
                "Email",
                placeholder="student@university.edu",
                label_visibility="collapsed",
                key="login_email_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="form-label">🔑 Password</p>', unsafe_allow_html=True)
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                label_visibility="collapsed",
                key="login_password_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button(
                "Sign In →",
                use_container_width=True,
            )

        # -----------------------------------------------------------------------
        # Handle submission
        # -----------------------------------------------------------------------
        if submit:
            # Client-side guard
            if not email.strip() or not password.strip():
                st.error("⚠️ Please enter both your email and password.")
            else:
                with st.spinner("Authenticating…"):
                    result = api_client.login(email.strip(), password.strip())

                if result.get("success"):
                    # Store auth state
                    sm.set_logged_in(
                        user_id=result["user_id"],
                        name=result["name"],
                        role=result["role"],
                        email=result["email"],
                        created_at=result.get("created_at", ""),
                    )
                    # Navigate to Dashboard on next rerun
                    sm.navigate_to("🏠 Dashboard")
                    st.success(f"✅ Welcome back, **{result['name']}**! Redirecting…")
                    st.rerun()
                else:
                    st.error(f"❌ {result.get('message', 'Login failed.')}")

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Redirect hint
    # -----------------------------------------------------------------------
    _, center_col2, _ = st.columns([1, 2, 1])
    with center_col2:
        st.markdown("""<p style="text-align:center; color:#94a3b8; font-size:0.9rem;"> Don't have an account? <span style="color:#a78bfa;"> Use the <strong>Register</strong> option in the sidebar. </span></p>""", unsafe_allow_html=True)
