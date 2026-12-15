import streamlit as st

from app_model.session import require_login

require_login()
st.title("Cancellation Forecast")
st.info("Coming next.")