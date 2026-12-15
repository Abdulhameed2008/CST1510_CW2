import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import log_in
from app_model.users import get_user, login_user, register_user

conn = connect_database()
create_user_table(conn)

st.title("UAE Tourism Information")
st.write("Log in or register to open the dashboard.")

login_tab, register_tab = st.tabs(["Log in", "Register"])

with login_tab:
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        ok, message = login_user(conn, username, password)
        if ok:
            user = get_user(conn, username.strip())
            log_in(user[1], user[3])          # the username and role stored in the database
            st.rerun()
        else:
            st.error(message)

with register_tab:
    with st.form("register_form"):
        new_name = st.text_input("Choose a username")
        new_password = st.text_input("Choose a password (8+ characters)", type="password")
        confirm = st.text_input("Confirm password", type="password")
        registered = st.form_submit_button("Register")
    if registered:
        if new_password != confirm:
            st.error("The two passwords do not match.")
        else:
            ok, message = register_user(conn, new_name, new_password)
            if ok:
                st.success(message)
            else:
                st.error(message)

conn.close()