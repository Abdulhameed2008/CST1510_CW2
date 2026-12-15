import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

require_login()

st.title("Price Predictor")
st.write("A random forest model learns how month, emirate and hotel class affect the nightly price, "
         "then predicts a price for a new booking.")

NUMBER_COLUMNS = ["checkin_month", "nights", "guests", "lead_days"]
TEXT_COLUMNS = ["emirate", "hotel_category", "channel"]
TARGET = "price_per_night_aed"

conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# ---- prepare the data ----
df["checkin_month"] = pd.to_datetime(df["checkin_date"], errors="coerce").dt.month   # 1 to 12
df = df.dropna(subset=NUMBER_COLUMNS + TEXT_COLUMNS + [TARGET])                      # drop unusable rows

if len(df) < 100:
    st.warning("Need at least 100 clean rows to train the model.")
    st.stop()

# ---- train the model (once per session, so the page stays fast) ----
if st.button("Retrain model"):
    st.session_state.pop("price_model", None)

if "price_model" not in st.session_state:
    X = df[NUMBER_COLUMNS + TEXT_COLUMNS]       # what the model looks at
    y = df[TARGET]                              # what it must predict
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # text columns -> 0/1 columns, numbers pass through unchanged
    prep = ColumnTransformer(
        [("text", OneHotEncoder(handle_unknown="ignore"), TEXT_COLUMNS)],
        remainder="passthrough",
    )
    model = Pipeline([
        ("prep", prep),
        ("forest", RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=42)),
    ])
    model.fit(X_train, y_train)

    predicted = model.predict(X_test)                      # predictions for rows it never saw
    guess_average = [y_train.mean()] * len(y_test)         # the "lazy" model: always the average

    # add up the importance of each 0/1 column to get one number per original column
    importance = pd.Series(model.named_steps["forest"].feature_importances_,
                           index=prep.get_feature_names_out())
    grouped = {}
    for name, value in importance.items():
        clean = name.split("__", 1)[1]
        for col in TEXT_COLUMNS:
            if clean.startswith(col + "_"):
                clean = col
        grouped[clean] = grouped.get(clean, 0) + value

    st.session_state["price_model"] = {
        "model": model,
        "r2": r2_score(y_test, predicted),
        "mae": mean_absolute_error(y_test, predicted),
        "lazy_mae": mean_absolute_error(y_test, guess_average),
        "test_rows": len(y_test),
        "importance": pd.Series(grouped).sort_values(ascending=False),
        "actual": y_test.values,
        "predicted": predicted,
    }

result = st.session_state["price_model"]

# ---- how good is the model? ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("R² score (1.0 = perfect)", round(result["r2"], 3))
c2.metric("Typical error (AED)", round(result["mae"], 1))
c3.metric("Error if we always guess the average (AED)", round(result["lazy_mae"], 1))
c4.metric("Test bookings", result["test_rows"])

left, right = st.columns(2)
left.subheader("What the model pays attention to")
left.bar_chart(result["importance"])
right.subheader("Actual vs predicted price (AED)")
right.scatter_chart(pd.DataFrame({"actual": result["actual"], "predicted": result["predicted"]}),
                    x="actual", y="predicted")

# ---- predict a new booking ----
st.subheader("Predict a price")
with st.form("predict_form"):
    a, b, c = st.columns(3)
    emirate = a.selectbox("Emirate", sorted(df["emirate"].unique()))
    category = b.selectbox("Hotel category", sorted(df["hotel_category"].unique()))
    channel = c.selectbox("Booking channel", sorted(df["channel"].unique()))
    d, e, f, g = st.columns(4)
    month = d.selectbox("Check-in month", list(range(1, 13)))
    nights = e.number_input("Nights", min_value=1, max_value=30, value=3)
    guests = f.number_input("Guests", min_value=1, max_value=10, value=2)
    lead_days = g.number_input("Days booked ahead", min_value=0, max_value=365, value=30)
    clicked = st.form_submit_button("Predict nightly price")

if clicked:
    new_row = pd.DataFrame([{
        "checkin_month": month, "nights": nights, "guests": guests, "lead_days": lead_days,
        "emirate": emirate, "hotel_category": category, "channel": channel,
    }])
    price = result["model"].predict(new_row[NUMBER_COLUMNS + TEXT_COLUMNS])[0]
    m1, m2 = st.columns(2)
    m1.metric("Predicted price per night (AED)", round(price, 2))
    m2.metric("Predicted total for the stay (AED)", round(price * nights, 2))
    st.caption(f"Typical error is about ±{result['mae']:.0f} AED per night.")