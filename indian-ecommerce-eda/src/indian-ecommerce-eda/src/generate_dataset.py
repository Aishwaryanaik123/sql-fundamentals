"""Generate a reproducible, realistic Indian e-commerce orders dataset (synthetic).

Run:  python src/generate_dataset.py
Output: data/raw/ecommerce_orders_raw.csv  (intentionally contains missing values & duplicates)
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
N = 12000

cities = {  # city: (state, region, tier, weight)
    "Mumbai": ("Maharashtra", "West", "Metro", 12), "Pune": ("Maharashtra", "West", "Tier-2", 6),
    "Delhi": ("Delhi", "North", "Metro", 13), "Gurugram": ("Haryana", "North", "Tier-2", 4),
    "Lucknow": ("Uttar Pradesh", "North", "Tier-2", 3), "Jaipur": ("Rajasthan", "North", "Tier-2", 3),
    "Bengaluru": ("Karnataka", "South", "Metro", 13), "Chennai": ("Tamil Nadu", "South", "Metro", 8),
    "Hyderabad": ("Telangana", "South", "Metro", 10), "Kochi": ("Kerala", "South", "Tier-2", 3),
    "Kolkata": ("West Bengal", "East", "Metro", 7), "Bhubaneswar": ("Odisha", "East", "Tier-2", 2),
    "Patna": ("Bihar", "East", "Tier-3", 2), "Ahmedabad": ("Gujarat", "West", "Tier-2", 5),
    "Indore": ("Madhya Pradesh", "Central", "Tier-2", 3), "Guwahati": ("Assam", "East", "Tier-3", 1),
    "Coimbatore": ("Tamil Nadu", "South", "Tier-3", 2), "Nagpur": ("Maharashtra", "West", "Tier-3", 2),
}
# category: (products, price lo, price hi, gross margin on LIST price, weight)
cats = {
    "Electronics": (["Smartphone", "Earbuds", "Smartwatch", "Power Bank", "Bluetooth Speaker"], 1200, 45000, 0.30, 24),
    "Fashion": (["Kurta Set", "Sneakers", "Saree", "Jeans", "Jacket"], 400, 6000, 0.62, 26),
    "Home & Kitchen": (["Mixer Grinder", "Cookware Set", "Bedsheet", "Air Fryer", "Storage Boxes"], 300, 9000, 0.50, 16),
    "Beauty & Personal Care": (["Face Serum", "Perfume", "Hair Dryer", "Skincare Kit"], 200, 3500, 0.66, 10),
    "Grocery & Gourmet": (["Dry Fruits Box", "Masala Combo", "Tea Pack", "Ghee 1L"], 150, 1800, 0.28, 12),
    "Books & Stationery": (["Exam Prep Book", "Novel", "Notebook Pack", "Pen Set"], 100, 900, 0.40, 5),
    "Sports & Fitness": (["Yoga Mat", "Dumbbell Set", "Cricket Bat", "Running Shoes"], 350, 7000, 0.48, 7),
}
pay = ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking", "Wallet"]
pay_w = [0.40, 0.17, 0.13, 0.20, 0.05, 0.05]
segments = ["Consumer", "Corporate", "Small Business"]

# Order dates: strong festive (Oct-Nov) and sale-season (Jan, Jul) seasonality, growth over time
dates = pd.date_range("2023-01-01", "2025-12-31")
month_w = {1: 1.1, 2: .85, 3: .95, 4: .9, 5: .9, 6: .85, 7: 1.15, 8: 1.0, 9: 1.0, 10: 1.9, 11: 1.7, 12: 1.2}
dw = np.array([month_w[d.month] * (1 + 0.35 * (d.year - 2023)) * (1.25 if d.weekday() >= 5 else 1) for d in dates])
order_date = rng.choice(dates, N, p=dw / dw.sum())

city_names = list(cities)
city_p = np.array([cities[c][3] for c in city_names], float); city_p /= city_p.sum()
city = rng.choice(city_names, N, p=city_p)
cat_names = list(cats)
cat_p = np.array([cats[c][4] for c in cat_names], float); cat_p /= cat_p.sum()
category = rng.choice(cat_names, N, p=cat_p)

rows = []
n_customers = 4200
for i in range(N):
    c = category[i]; prods, lo, hi, margin, _ = cats[c]
    price = float(np.round(np.exp(rng.uniform(np.log(lo), np.log(hi))), -1))
    od = pd.Timestamp(order_date[i]); festive = od.month in (10, 11)
    # discounts deeper during festive sale
    disc = float(rng.choice([0, 5, 10, 15, 20, 25, 30, 40, 50, 60],
                            p=[.08, .08, .14, .14, .16, .12, .10, .08, .06, .04] if festive
                            else [.22, .14, .16, .14, .12, .08, .06, .04, .03, .01]))
    qty = int(rng.choice([1, 2, 3, 4, 5], p=[.62, .22, .10, .04, .02]))
    if price > 15000: qty = 1
    tier = cities[city[i]][2]
    method = rng.choice(pay, p=pay_w)
    base_days = {"Metro": 2.5, "Tier-2": 4, "Tier-3": 6}[tier]
    delivery = int(max(1, round(rng.normal(base_days + (1 if festive else 0), 1.3))))
    # returns: higher for COD, fashion, long deliveries, deep discounts
    p_ret = 0.05 + (0.07 if method == "Cash on Delivery" else 0) + (0.08 if c == "Fashion" else 0) \
            + (0.02 * max(0, delivery - 5)) + (0.03 if disc >= 40 else 0)
    returned = rng.random() < p_ret
    rating = int(np.clip(round(rng.normal(4.1 - (0.25 * max(0, delivery - 4)) - (1.2 if returned else 0), 0.9)), 1, 5))
    gross = price * qty
    revenue = gross * (1 - disc / 100)
    cost = gross * (1 - margin)            # cost fixed from list price & category margin
    shipping = {"Metro": 45, "Tier-2": 70, "Tier-3": 110}[tier] * qty ** 0.5
    profit = revenue - cost - shipping
    if returned: profit = -shipping * 2    # refunded; reverse-logistics loss
    rows.append(dict(
        order_id=f"ORD{100000 + i}", order_date=od.date(), customer_id=f"CUST{rng.integers(1, n_customers):05d}",
        segment=rng.choice(segments, p=[.7, .12, .18]), city=city[i], state=cities[city[i]][0],
        region=cities[city[i]][1], city_tier=tier, category=c, product=rng.choice(prods),
        unit_price_inr=price, quantity=qty, discount_pct=disc, payment_method=method,
        delivery_days=delivery, returned="Yes" if returned else "No", customer_rating=rating,
        sales_inr=round(revenue if not returned else 0, 2), profit_inr=round(profit, 2),
        gross_value_inr=round(gross, 2)))
df = pd.DataFrame(rows)

# --- inject realistic data-quality problems ---
for col, frac in [("customer_rating", .04), ("delivery_days", .02), ("payment_method", .01), ("segment", .01)]:
    df.loc[rng.choice(df.index, int(N * frac), replace=False), col] = np.nan
idx = rng.choice(df.index, 60, replace=False)
df.loc[idx, "city"] = df.loc[idx, "city"].str.upper()                              # inconsistent casing
df.loc[rng.choice(df.index, 15, replace=False), "delivery_days"] = -1             # invalid values
df = pd.concat([df, df.sample(80, random_state=1)], ignore_index=True)            # duplicates
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

out = Path(__file__).resolve().parents[1] / "data" / "raw" / "ecommerce_orders_raw.csv"
df.to_csv(out, index=False)
print(f"Saved {len(df):,} rows x {df.shape[1]} cols -> {out}")
