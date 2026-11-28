"""Build dashboard/ecommerce_dashboard.html (offline, interactive) from the cleaned data.
Run: python src/build_dashboard.py
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data" / "processed" / "ecommerce_orders_clean.csv", parse_dates=["order_date"])

years = sorted(d.year.unique().tolist())
regions = sorted(d.region.unique())
cats = sorted(d.category.unique())
pays = sorted(d.payment_method.unique())
cities = sorted(d.city.unique())
tiers = ["Metro", "Tier-2", "Tier-3"]
disc_bands = ["0%", "1-10%", "11-20%", "21-30%", "31-40%", "41%+"]
del_bands = ["1-2d", "3-4d", "5-6d", "7d+"]

rows = []
for r in d.itertuples():
    rows.append([years.index(r.year), int(r.month), regions.index(r.region), cats.index(r.category),
                 pays.index(r.payment_method), cities.index(r.city), tiers.index(r.city_tier),
                 disc_bands.index(r.discount_band), del_bands.index(r.delivery_band), int(r.is_returned),
                 int(round(r.sales_inr)), int(round(r.profit_inr)),
                 -1 if pd.isna(r.customer_rating) else int(r.customer_rating),
                 int(r.delivery_days), int(r.discount_pct)])

data = {"meta": dict(years=years, regions=regions, cats=cats, pays=pays, cities=cities, tiers=tiers,
                     discBands=disc_bands, delBands=del_bands), "rows": rows}
html = (ROOT / "src" / "dashboard_template.html").read_text(encoding="utf-8")
out = ROOT / "dashboard" / "ecommerce_dashboard.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html.replace("__DATA__", json.dumps(data, separators=(",", ":"))), encoding="utf-8")
print(f"Built {out}  ({out.stat().st_size/1024:.0f} KB, {len(rows):,} rows)")
