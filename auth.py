
import streamlit as st
from database import create_users_table, register_user, login_user


def show_auth_page():
    create_users_table()

    # Authentication page styling
    st.markdown("""
    <style>
    /* Full-page gradient background */
    .stApp {
        background: linear-gradient(
            135deg,
            #0f172a 0%,
            #1e3a8a 48%,
            #6d28d9 100%
        );
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1150px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    /* Left welcome panel */
    .auth-welcome {
        padding: 42px 28px;
        min-height: 450px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        color: white;
    }

    .auth-welcome .brand-icon {
        font-size: 48px;
        margin-bottom: 15px;
    }

    .auth-welcome h1 {
        color: white;
        font-size: 38px;
        font-weight: 800;
        line-height: 1.2;
        margin-bottom: 15px;
    }

    .auth-welcome p {
        color: #dbeafe;
        font-size: 16px;
        line-height: 1.7;
    }

    .auth-feature {
        color: #f8fafc;
        font-size: 15px;
        margin-top: 17px;
    }

    .auth-tag {
        display: inline-block;
        background: rgba(255,255,255,0.14);
        color: #ffffff;
        padding: 8px 14px;
        border-radius: 20px;
        font-size: 13px;
        margin-top: 18px;
    }

    /* Right card */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border: 1px solid rgba(255,255,255,0.35);
        border-radius: 22px;
        padding: 20px;
        box-shadow: 0 18px 45px rgba(0,0,0,0.20);
    }

    /* Headings inside auth card */
    .auth-card-title {
        color: #172554;
        font-size: 27px;
        font-weight: 800;
        margin-bottom: 3px;
    }

    .auth-card-subtitle {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 18px;
    }

    /* Input labels */
    div[data-testid="stTextInput"] label p {
        color: #334155 !important;
        font-weight: 600 !important;
    }

    /* Input fields */
    div[data-testid="stTextInput"] input {
        background: #f8fafc !important;
        color: #172033 !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        min-height: 44px;
        -webkit-text-fill-color: #172033 !important;
    }

    div[data-testid="stTextInput"] input:focus {
        border: 1px solid #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.15) !important;
    }

    /* Form submit buttons */
    div[data-testid="stFormSubmitButton"] button {
        background: linear-gradient(90deg, #2563eb, #7c3aed) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        min-height: 46px;
        font-weight: 700 !important;
        transition: 0.2s ease;
    }

    div[data-testid="stFormSubmitButton"] button p {
        color: white !important;
        font-weight: 700 !important;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(90deg, #1d4ed8, #6d28d9) !important;
        transform: translateY(-1px);
    }

    /* Login and signup tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        border-bottom: 1px solid #e2e8f0;
    }

    .stTabs [data-baseweb="tab"] {
        color: #64748b !important;
        font-weight: 650 !important;
    }

    .stTabs [aria-selected="true"] {
        color: #4f46e5 !important;
    }

    /* Messages */
    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Hide sidebar on authentication page */
    section[data-testid="stSidebar"] {
        display: none;
    }

    @media (max-width: 750px) {
        .block-container {
            padding: 1rem;
        }

        .auth-welcome {
            min-height: auto;
            padding: 15px 5px;
        }

        .auth-welcome h1 {
            font-size: 29px;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    # Two-column authentication layout
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown("""
        <div class="auth-welcome">
            <div class="brand-icon">🛒</div>
            <h1>Supermarket<br>Sales Analytics</h1>
            <p>
                Turn everyday sales data into meaningful business insights.
                Explore performance, understand customers and make smarter
                decisions with data.
            </p>
            <div class="auth-feature">📊 &nbsp; Sales performance tracking</div>
            <div class="auth-feature">📦 &nbsp; Product and category insights</div>
            <div class="auth-feature">💡 &nbsp; Data-driven business decisions</div>
            <div class="auth-tag">Your data. Your insights. Your growth.</div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        with st.container(border=True):
            st.markdown(
                '<div class="auth-card-title">Welcome!</div>'
                '<div class="auth-card-subtitle">'
                'Sign in or create an account to continue.'
                '</div>',
                unsafe_allow_html=True
            )

            login_tab, signup_tab = st.tabs(["Login", "Create Account"])

            # LOGIN
            with login_tab:
                st.subheader("Welcome Back")

                with st.form("login_form"):
                    email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password"
                    )

                    login_button = st.form_submit_button(
                        "Login to Dashboard",
                        use_container_width=True
                    )

                    if login_button:
                        if not email.strip() or not password:
                            st.error("Please enter your email and password.")
                        else:
                            user = login_user(email.strip(), password)

                            if user:
                                st.session_state["logged_in"] = True
                                st.session_state["user"] = user
                                st.rerun()
                            else:
                                st.error("Invalid email or password.")

            # SIGNUP
            with signup_tab:
                st.subheader("Create Your Account")

                with st.form("signup_form"):
                    full_name = st.text_input(
                        "Full Name",
                        placeholder="Enter your full name"
                    )

                    signup_email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email"
                    )

                    new_password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="At least 8 characters"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Enter your password again"
                    )

                    signup_button = st.form_submit_button(
                        "Create My Account",
                        use_container_width=True
                    )

                    if signup_button:
                        if not full_name.strip() or not signup_email.strip():
                            st.error("Please fill in all required fields.")

                        elif (
                            "@" not in signup_email
                            or "." not in signup_email.split("@")[-1]
                        ):
                            st.error("Please enter a valid email address.")

                        elif len(new_password) < 8:
                            st.error(
                                "Password must contain at least 8 characters."
                            )

                        elif new_password != confirm_password:
                            st.error("Passwords do not match.")

                        else:
                            success, message = register_user(
                                full_name.strip(),
                                signup_email.strip(),
                                new_password
                            )

                            if success:
                                st.success(
                                    message + " You can now log in."
                                )
                            else:
                                st.error(message)

            st.markdown(
                "<p style='text-align:center;color:#94a3b8;"
                "font-size:12px;margin-top:12px;'>"
                "Supermarket Sales Analytics | Secure Account Access"
                "</p>",
                unsafe_allow_html=True
            )
