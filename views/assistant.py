import streamlit as st

from app_model.session import require_login

require_login()
st.title("Ask the AI")
st.info("Coming next.")