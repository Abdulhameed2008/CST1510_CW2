import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.users import MAX_FAILED, WINDOW_MINUTES, create_attempts_table

require_login()
st.title("Security Monitor")

conn = connect_database()
create_attempts_table(conn)
attempts = pd.read_sql("SELECT * FROM login_attempts ORDER BY id DESC", conn)
locked = pd.read_sql(
    "SELECT username, COUNT(*) AS failures FROM login_attempts "
    "WHERE success = 0 AND attempted_at > datetime('now', ?) "
    "GROUP BY username HAVING COUNT(*) >= ?",
    conn,
    params=(f"-{WINDOW_MINUTES} minutes", MAX_FAILED),
)
bookings = get_all_records(conn)
conn.close()

# ---- part 1: login activity ----
st.header("Login activity")

if attempts.empty:
    st.info("No login attempts logged yet. Log out and log in again to create some.")
else:
    failed = attempts[attempts["success"] == 0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Login attempts", len(attempts))
    c2.metric("Failed attempts", len(failed))
    c3.metric("Failure rate", f"{len(failed) / len(attempts) * 100:.1f}%")
    c4.metric("Locked out now", len(locked))

    left, right = st.columns(2)
    left.subheader("Failed attempts per username")
    if failed.empty:
        left.write("No failed attempts.")
    else:
        left.bar_chart(failed["username"].value_counts())
    right.subheader("Currently locked usernames")
    if locked.empty:
        right.write("Nobody is locked out.")
    else:
        right.dataframe(locked, hide_index=True)

    st.subheader("Latest 20 attempts (times are UTC)")
    st.dataframe(attempts.head(20), hide_index=True)

# ---- part 2: suspected fraud in the bookings ----
st.header("Suspected fraud in bookings")

if bookings.empty:
    st.info("No bookings loaded. Run `python load_data.py` first.")
    st.stop()

bookings["lead_group"] = pd.cut(
    bookings["lead_days"],
    bins=[-1, 2, 14, 60, 400],
    labels=["0-2 days", "3-14 days", "15-60 days", "60+ days"],
)
flagged = bookings[bookings["suspected_fraud"] == 1]

c1, c2, c3 = st.columns(3)
c1.metric("Flagged bookings", len(flagged))
c2.metric("Share of all bookings", f"{len(flagged) / len(bookings) * 100:.1f}%")
c3.metric("Avg flagged price (AED)", round(flagged["total_price_aed"].mean(), 2))

a, b, c = st.columns(3)
a.subheader("Fraud rate by channel (%)")
a.bar_chart(bookings.groupby("channel")["suspected_fraud"].mean() * 100)
b.subheader("Fraud rate by payment method (%)")
b.bar_chart(bookings.groupby("payment_method")["suspected_fraud"].mean() * 100)
c.subheader("Fraud rate by booking lead time (%)")
c.bar_chart(bookings.groupby("lead_group", observed=True)["suspected_fraud"].mean() * 100)

st.subheader("Highest-value flagged bookings")
st.dataframe(
    flagged.sort_values("total_price_aed", ascending=False).head(20),
    hide_index=True,
)