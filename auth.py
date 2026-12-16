"""Streamlit authentication UI and page guard for MLingo."""
import streamlit as st
import database as db


def init_auth():
    db.init_db()
    st.session_state.setdefault("mlingo_user", None)


def login_screen():
    init_auth()
    st.markdown("<div style='text-align:center'><h1>🦉 Welcome to MLingo</h1><p>Learn Machine Learning, one lesson at a time.</p></div>", unsafe_allow_html=True)
    login_tab, register_tab = st.tabs(["🔐 Log in", "✨ Create account"])
    with login_tab:
        with st.form("mlingo_login_form"):
            email = st.text_input("Email address", key="login_email").strip().lower()
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            user = db.authenticate(email, password)
            if user:
                st.session_state.mlingo_user = user
                st.session_state.pop("mlingo_auth_error", None)
                st.rerun()
            else:
                st.error("Email or password is incorrect.")
    with register_tab:
        with st.form("mlingo_register_form"):
            name = st.text_input("Display name", max_chars=40)
            email = st.text_input("Email address").strip().lower()
            password = st.text_input("Create password (at least 10 characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            accepted = st.checkbox("I understand this is a learning demo and my progress is stored in this app's database.")
            submitted = st.form_submit_button("Create my account", use_container_width=True)
        if submitted:
            if password != confirm:
                st.error("The passwords do not match.")
            elif not accepted:
                st.warning("Please confirm the account notice to continue.")
            else:
                ok, result = db.create_user(email, name, password)
                if ok:
                    st.session_state.mlingo_user = result
                    st.success("Account created. Welcome to MLingo!")
                    st.rerun()
                else:
                    st.error(result)
    st.caption("Passwords are stored as salted PBKDF2-SHA256 hashes, never as plain text. Email verification and password-reset email are not configured in this local demo.")


def require_login():
    """Call near the top of every protected Streamlit page, after set_page_config."""
    init_auth()
    user = st.session_state.get("mlingo_user")
    if not user:
        login_screen()
        st.stop()
    fresh = db.get_user(user["id"])
    if not fresh:
        st.session_state.mlingo_user = None
        st.warning("Your session has expired. Please log in again.")
        login_screen()
        st.stop()
    st.session_state.mlingo_user = fresh
    return fresh


def sidebar_account(user):
    with st.sidebar:
        st.markdown(f"### 👋 {user['display_name']}")
        st.caption(user["email"])
        if st.button("Log out", key="mlingo_logout", use_container_width=True):
            st.session_state.mlingo_user = None
            for key in list(st.session_state.keys()):
                if key.startswith("mlingo_") and key != "mlingo_user":
                    del st.session_state[key]
            st.rerun()
