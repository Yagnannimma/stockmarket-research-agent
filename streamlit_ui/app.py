import streamlit as st
from streamlit_ui.services.api import login, signup

st.set_page_config(page_title="Stock Market Agent", layout="wide")

st.title("Stock Market Agent")
st.write("A simple agentic stock research workspace with AI-powered stock analysis, portfolio tracking, and workflow logs.")

if "access_token" not in st.session_state:
    st.session_state.access_token = None

with st.expander("Login or sign up"):
    cols = st.columns(2)
    with cols[0]:
        st.subheader("Login")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login"):
            try:
                response = login(login_email, login_password)
                st.session_state.access_token = response["access_token"]
                st.success("Logged in successfully")
                st.experimental_rerun()
            except Exception as exc:
                st.error(str(exc))

    with cols[1]:
        st.subheader("Sign up")
        signup_email = st.text_input("Email", key="signup_email")
        signup_name = st.text_input("Full name", key="signup_name")
        signup_password = st.text_input("Password", type="password", key="signup_password")
        if st.button("Create account"):
            try:
                signup(signup_email, signup_password, signup_name)
                st.success("Account created. Please log in.")
            except Exception as exc:
                st.error(str(exc))

if st.session_state.access_token:
    st.success("Authenticated")
    st.markdown("- [Dashboard](dashboard)")
    st.markdown("- [Stock Analysis](stock_analysis)")
    st.markdown("- [Portfolio](portfolio)")
    st.markdown("- [Agent Reasoning](agent_reasoning)")
    if st.button("Logout"):
        st.session_state.access_token = None
        st.experimental_rerun()
else:
    st.info("Use the login panel to authenticate and unlock the dashboard pages.")
