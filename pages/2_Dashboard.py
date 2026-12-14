import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("UAE Tourism Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

#clean the data
df["checkin_date"] = pd.to_datetime(df["checkin_date"], errors="coerce")   # bad dates become NaT
df["source_market"] = df["source_market"].fillna("Unknown")                # missing market -> Unknown
df = df.dropna(subset=["checkin_date", "price_per_night_aed"])             # drop unusable rows
df["month"] = df["checkin_date"].dt.strftime("%Y-%m")                      # e.g. 2024-03

#sidebar filters
st.sidebar.header("Filters")
emirate_choices = sorted(df["emirate"].unique())
category_choices = sorted(df["hotel_category"].unique())
channel_choices = sorted(df["channel"].unique())

chosen_emirates = st.sidebar.multiselect("Emirate", emirate_choices, default=emirate_choices)
chosen_categories = st.sidebar.multiselect("Hotel category", category_choices, default=category_choices)
chosen_channels = st.sidebar.multiselect("Booking channel", channel_choices, default=channel_choices)

df = df[
    df["emirate"].isin(chosen_emirates)
    & df["hotel_category"].isin(chosen_categories)
    & df["channel"].isin(chosen_channels)
]

if df.empty:
    st.warning("No bookings match these filters.")
    st.stop()

#headline numbers
revenue = df.loc[df["cancelled"] == 0, "total_price_aed"].sum()   # cancelled bookings earn nothing

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Bookings", f"{len(df):,}")
c2.metric("Avg price per night (AED)", round(df["price_per_night_aed"].mean(), 2))
c3.metric("Revenue (AED)", f"{revenue:,.0f}")
c4.metric("Cancellation rate", f"{df['cancelled'].mean() * 100:.1f}%")
c5.metric("Suspected fraud", f"{df['suspected_fraud'].mean() * 100:.1f}%")

#charts, row 1: seasonality
left, right = st.columns(2)
left.subheader("Bookings per check-in month")
left.bar_chart(df.groupby("month").size())
right.subheader("Average price per night by month (AED)")
right.line_chart(df.groupby("month")["price_per_night_aed"].mean())

#charts, row 2: where and who
left, right = st.columns(2)
left.subheader("Average price per night by emirate (AED)")
left.bar_chart(df.groupby("emirate")["price_per_night_aed"].mean())
right.subheader("Cancellation rate by booking channel (%)")
right.bar_chart(df.groupby("channel")["cancelled"].mean() * 100)

#charts, row 3: visitors 
left, right = st.columns(2)
left.subheader("Bookings by visitor market")
left.bar_chart(df["source_market"].value_counts())
right.subheader("Bookings by hotel category")
right.bar_chart(df["hotel_category"].value_counts())