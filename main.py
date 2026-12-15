import streamlit as st

from app_model.session import init_session, log_out

st.set_page_config(page_title="UAE Tourism Information", layout="wide")
init_session()

if st.session_state["logged_in"]:
    pages = {
        "Home": [
            st.Page("views/home.py", title="Home", icon="🏠", default=True),
        ],
        "AI & Data Science": [
            st.Page("views/dashboard.py", title="Dashboard", icon="📊"),
            st.Page("views/forecast.py", title="Cancellation Forecast", icon="🤖"),
        ],
        "IT Operations": [
            st.Page("views/data.py", title="Data Explorer", icon="🗄️"),
            st.Page("views/manage.py", title="Manage Records", icon="🛠️"),
        ],
        "Cybersecurity": [
            st.Page("views/security.py", title="Security Monitor", icon="🔒"),
        ],
        "AI Assistant": [
            st.Page("views/assistant.py", title="Ask the AI", icon="💬"),
        ],
    }
    st.sidebar.write(f"Signed in as **{st.session_state['username']}**")
    if st.sidebar.button("Log out"):
        log_out()
        st.rerun()
else:
    pages = [st.Page("views/login.py", title="Log in", icon="🔑")]

st.navigation(pages).run()