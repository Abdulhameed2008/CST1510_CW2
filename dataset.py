"""
dataset.py -  a SYNTHETIC UAE tourism bookings dataset (2,000 rows).

The data is simulated, not real. Patterns (winter peak, prices by emirate and
hotel class, cancellations rising with lead time, fraud risk linked to last-minute
third-party bookings) are built in on purpose so the charts, the ML model and the
security page have something real to find. The seed makes the result repeatable.

Run it:  python dataset.py     ->  writes DATA/raw.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)          # fixed seed = same data every run
N = 2000
OUT_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# ---- Settings: categories, weights and price levels -------------------------
emirates = ["Dubai", "Abu Dhabi", "Sharjah", "Ras Al Khaimah", "Fujairah", "Ajman"]
emirate_p = [0.50, 0.20, 0.10, 0.10, 0.06, 0.04]
emirate_mult = {"Dubai": 1.0, "Abu Dhabi": 0.9, "Sharjah": 0.55,
                "Ras Al Khaimah": 0.7, "Fujairah": 0.6, "Ajman": 0.45}

categories = ["5 star", "4 star", "1-3 star"]
category_p = [0.30, 0.40, 0.30]
base_price = {"5 star": 950, "4 star": 480, "1-3 star": 240}   # AED per night

markets = ["India", "United Kingdom", "Saudi Arabia", "Russia", "Germany",
           "China", "USA", "Pakistan"]
market_p = [0.22, 0.14, 0.12, 0.12, 0.09, 0.09, 0.08, 0.14]

channels = ["direct", "online_agency", "third_party"]
channel_p = [0.30, 0.50, 0.20]

payments = ["card", "bank_transfer", "digital_wallet"]
payment_p = [0.65, 0.15, 0.20]

# Seasonality: UAE winters are busy and expensive, summers are quiet
season = {1: 1.25, 2: 1.25, 3: 1.15, 4: 0.95, 5: 0.80, 6: 0.65,
          7: 0.60, 8: 0.60, 9: 0.75, 10: 0.95, 11: 1.20, 12: 1.40}

# ---- Build the columns -------------------------------------------------------
# Check-in dates over two years, more likely in busy months
all_days = pd.date_range("2024-01-01", "2025-12-31")
day_weights = np.array([season[d.month] for d in all_days])
day_weights = day_weights / day_weights.sum()
checkin = pd.to_datetime(rng.choice(all_days, size=N, p=day_weights))

lead_days = np.clip(rng.exponential(35, N).astype(int), 0, 180)   # booked this many days ahead
booking_date = checkin - pd.to_timedelta(lead_days, unit="D")

nights = rng.choice([1, 2, 3, 4, 5, 7, 10], size=N, p=[0.12, 0.22, 0.22, 0.16, 0.12, 0.10, 0.06])
guests = rng.choice([1, 2, 3, 4, 5], size=N, p=[0.20, 0.45, 0.15, 0.15, 0.05])
emirate = rng.choice(emirates, size=N, p=emirate_p)
category = rng.choice(categories, size=N, p=category_p)
source_market = rng.choice(markets, size=N, p=market_p)
channel = rng.choice(channels, size=N, p=channel_p)
payment = rng.choice(payments, size=N, p=payment_p)

# Price per night = class price x emirate x season x a little noise
price_night = np.array([
    base_price[category[i]] * emirate_mult[emirate[i]] * season[checkin[i].month]
    for i in range(N)
]) * rng.normal(1.0, 0.10, N)
price_night = np.round(price_night, 2)
total_price = np.round(price_night * nights, 2)

# Cancellation: more likely with long lead time and third-party channel
p_cancel = 0.06 + 0.0012 * lead_days + 0.07 * (channel == "third_party")
cancelled = (rng.random(N) < np.clip(p_cancel, 0, 0.6)).astype(int)

# Suspected fraud: last-minute, third-party, digital wallet and very high prices raise the risk
high_price = price_night > np.percentile(price_night, 90)
p_fraud = (0.01 + 0.05 * (lead_days <= 2) + 0.03 * (channel == "third_party")
           + 0.03 * (payment == "digital_wallet") + 0.03 * high_price)
suspected_fraud = (rng.random(N) < p_fraud).astype(int)

df = pd.DataFrame({
    "booking_id": [f"BK{i:05d}" for i in range(1, N + 1)],
    "booking_date": booking_date.strftime("%Y-%m-%d"),
    "checkin_date": checkin.strftime("%Y-%m-%d"),
    "lead_days": lead_days,
    "nights": nights,
    "guests": guests,
    "emirate": emirate,
    "hotel_category": category,
    "source_market": source_market,
    "channel": channel,
    "payment_method": payment,
    "price_per_night_aed": price_night,
    "total_price_aed": total_price,
    "cancelled": cancelled,
    "suspected_fraud": suspected_fraud,
})

# A little missing data on purpose, so the cleaning step has something to handle
missing_rows = rng.choice(N, size=int(N * 0.01), replace=False)
df.loc[missing_rows, "source_market"] = np.nan

df = df.sort_values("booking_date").reset_index(drop=True)

OUT_FILE.parent.mkdir(exist_ok=True)
df.to_csv(OUT_FILE, index=False)
print(f"Saved {len(df)} rows to {OUT_FILE}")