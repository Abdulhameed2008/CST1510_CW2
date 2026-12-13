import pandas as pd
import streamlit as st

st.title("My app")
name = st.text_input("What is your name?")
amount = st.slider("Pick a number", 0, 100, 50)
st.metric("Doubled", amount * 2)

if name:
    st.write(f"Hello {name}! Your number doubled is {amount * 2}.")

table = pd.DataFrame({"x": range(10), "y": [i * amount for i in range(10)]})
st.line_chart(table, x="x", y="y")
