import streamlit as st

from app_model.session import require_login

require_login()

st.title("UAE Tourism Information")
st.write(f"Welcome, {st.session_state['username']}. Pick a section in the sidebar.")

a, b, c, d = st.columns(4)
a.subheader("📊 AI & Data Science")
a.write("Dashboard of bookings, prices and seasons, plus a model that predicts nightly prices.")
b.subheader("🗄️ IT Operations")
b.write("Browse the database and create, update or delete booking records.")
c.subheader("🔒 Cybersecurity")
c.write("Login attempts, lockouts and suspected fraud in bookings.")
d.subheader("💬 AI Assistant")
d.write("One chatbot that answers questions about all three sections.")