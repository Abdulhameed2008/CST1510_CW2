import streamlit as st

from pathlib import Path
from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.session import init_session, log_out

st.set_page_config(page_title="UAE Tourism Information", layout="wide")
init_session()

# first start on a fresh server: build the database from DATA/raw.csv
conn = connect_database()
create_user_table(conn)
has_records = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='records'"
).fetchone()
if has_records is None or count_records(conn) == 0:
    load_csv(conn, Path(__file__).parent / "DATA" / "raw.csv")
conn.close()

if st.session_state["logged_in"]:
    pages = {
        "Home": [
            st.Page("views/home.py", title="Home", icon="🏠", default=True),
        ],
        "AI & Data Science": [
            st.Page("views/dashboard.py", title="Dashboard", icon="📊"),
        ],
        "IT Operations": [
            st.Page("views/data.py", title="Data Explorer", icon="🗄️"),
            st.Page("views/manage.py", title="Manage Records", icon="🛠️"),
        ],
        "Cybersecurity": [
            st.Page("views/security.py", title="Security Monitor", icon="🔒"),
        ],
        "AI Assistant": [
            st.Page("views/ask_ai.py", title="Ask the AI", icon="💬"),
        ],
    }
    st.sidebar.write(f"Signed in as **{st.session_state['username']}**")
    if st.sidebar.button("Log out"):
        log_out()
        st.rerun()
else:
    pages = [st.Page("views/login.py", title="Log in", icon="🔑")]

st.navigation(pages).run()