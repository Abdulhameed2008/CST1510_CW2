import os

import pandas as pd
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai, build_site_summary
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.users import MAX_FAILED, WINDOW_MINUTES, create_attempts_table

require_login()

st.title("AI Assistant")
st.caption(f"Ask about prices and bookings, the price model, security or the database. Provider: {AI_PROVIDER}")

# ---- find the key: environment variable first, then .streamlit/secrets.toml ----
api_key = os.environ.get("AI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets["AI_API_KEY"]
    except Exception:                      # no secrets file, or no such key
        api_key = None

if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at aistudio.google.com (Gemini) or console.groq.com (Groq).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

# ---- collect what the AI may know about the whole site (counts only) ----
conn = connect_database()
create_attempts_table(conn)
df = get_all_records(conn)
attempts = pd.read_sql("SELECT success FROM login_attempts", conn)
locked = pd.read_sql(
    "SELECT username FROM login_attempts "
    "WHERE success = 0 AND attempted_at > datetime('now', ?) "
    "GROUP BY username HAVING COUNT(*) >= ?",
    conn,
    params=(f"-{WINDOW_MINUTES} minutes", MAX_FAILED),
)
user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

login_info = {
    "attempts": len(attempts),
    "failed": int((attempts["success"] == 0).sum()),
    "locked": len(locked),
    "users": user_count,
    "max_failed": MAX_FAILED,
    "window_minutes": WINDOW_MINUTES,
}
site_text = build_site_summary(df, login_info, st.session_state.get("price_model"))

# ---- the chat ----
if "chat" not in st.session_state:
    st.session_state["chat"] = []          # list of {"role": "user" or "assistant", "content": ...}

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask about prices, bookings, the model, security or the database")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"][-8:], extra_context=site_text)
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()