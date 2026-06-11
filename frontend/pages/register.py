"""
pages/register.py — Live Registration page for the Mental Health Support System.

Phase 2: Connects to POST /api/register.
         Shows validation errors inline; navigates to Login on success.
"""

import streamlit as st
import api_client
import session_manager as sm


def render():
    """Render the Register page."""

    # -----------------------------------------------------------------------
    # Page Header
    # -----------------------------------------------------------------------
    st.markdown("""<div class="page-header"><div class="page-icon">🌱</div><h1 class="page-title">Create Account</h1><p class="page-subtitle">Begin your mental wellness journey today</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Registration Form
    # -----------------------------------------------------------------------
    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        with st.form("register_form", clear_on_submit=False):
            st.markdown('<p class="form-label">👤 Full Name</p>', unsafe_allow_html=True)
            name = st.text_input(
                "Full Name",
                placeholder="Your full name",
                label_visibility="collapsed",
                key="reg_name_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="form-label">📧 Email Address</p>', unsafe_allow_html=True)
            email = st.text_input(
                "Email",
                placeholder="student@university.edu",
                label_visibility="collapsed",
                key="reg_email_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="form-label">🎓 Role</p>', unsafe_allow_html=True)
            role = st.selectbox(
                "Role",
                options=["Student", "Counselor", "Admin"],
                label_visibility="collapsed",
                key="reg_role_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="form-label">🔑 Password <span style="color:#64748b; font-size:0.8rem;">(min. 8 characters)</span></p>', unsafe_allow_html=True)
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Create a strong password",
                label_visibility="collapsed",
                key="reg_password_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="form-label">🔑 Confirm Password</p>', unsafe_allow_html=True)
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Repeat your password",
                label_visibility="collapsed",
                key="reg_confirm_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            terms = st.checkbox(
                "I agree to the Terms of Service and Privacy Policy",
                key="reg_terms_input",
            )

            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button(
                "Create Account →",
                use_container_width=True,
            )

        # -----------------------------------------------------------------------
        # Handle submission
        # -----------------------------------------------------------------------
        if submit:
            if not terms:
                st.error("⚠️ You must agree to the Terms of Service to continue.")
            elif not all([name.strip(), email.strip(), password.strip(), confirm_password.strip()]):
                st.error("⚠️ Please fill in all fields.")
            else:
                with st.spinner("Creating your account…"):
                    result = api_client.register(
                        name=name.strip(),
                        email=email.strip(),
                        password=password,
                        confirm_password=confirm_password,
                        role=role.lower(),
                    )

                if result.get("success"):
                    st.success(
                        "🎉 **Account created successfully!**  \n"
                        "Please sign in using the **Login** page."
                    )
                    sm.navigate_to("🔐 Login")
                    st.balloons()
                else:
                    st.error(f"❌ {result.get('message', 'Registration failed.')}")

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Redirect hint
    # -----------------------------------------------------------------------
    _, center_col2, _ = st.columns([1, 2, 1])
    with center_col2:
        st.markdown("""<p style="text-align:center; color:#94a3b8; font-size:0.9rem;"> Already have an account? <span style="color:#a78bfa;"> Use the <strong>Login</strong> option in the sidebar. </span></p>""", unsafe_allow_html=True)
