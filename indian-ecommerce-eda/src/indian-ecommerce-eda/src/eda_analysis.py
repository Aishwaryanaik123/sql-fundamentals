"""Exploratory Data Analysis - Indian E-commerce Orders (2023-2025)

Pipeline: load -> inspect -> clean -> feature engineering -> analysis -> charts -> findings
Run:  python src/eda_analysis.py
Outputs: data/processed/*.csv, outputs/figures/*.png, outputs/tables/*.csv, outputs/key_findings.json
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ecommerce_orders_raw.csv"
PROC = ROOT / "data" / "processed"
FIG = ROOT / "outputs" / "figures"
TAB = ROOT / "outputs" / "tables"
for p in (PROC, FIG, TAB):
    p.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "axes.titleweight": "bold", "font.size": 10})
C = {"main": "#1f4e79", "accent": "#e07a1f", "good": "#2e8b57", "bad": "#c0392b", "grey": "#8d99a6"}
lakh = FuncFormatter(lambda x, _: f"₹{x/1e5:,.0f}L")
crore = FuncFormatter(lambda x, _: f"₹{x/1e7:,.1f}Cr")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)
    print("  saved", name)


# ------------------------------------------------------------------ 1. LOAD & INSPECT
print("=== 1. LOAD & INSPECT ===")
df = pd.read_csv(RAW, parse_dates=["order_date"])
print("Shape:", df.shape)
print(df.dtypes.to_string())
print("\nMissing values:\n", df.isna().sum()[df.isna().sum() > 0].to_string())
print("Duplicate rows:", df.duplicated().sum())
quality = {"raw_rows": len(df), "duplicates": int(df.duplicated().sum()),
           "missing": df.isna().sum()[df.isna().sum() > 0].to_dict(),
           "invalid_delivery_days": int((df.delivery_days < 0).sum())}

# ------------------------------------------------------------------ 2. CLEAN
print("\n=== 2. CLEANING ===")
df = df.drop_duplicates().copy()
df["city"] = df["city"].str.title()                               # fix inconsistent casing
df.loc[df.delivery_days < 0, "delivery_days"] = np.nan             # invalid -> missing
df["delivery_days"] = df.groupby("city_tier")["delivery_days"].transform(lambda s: s.fillna(s.median()))
df["payment_method"] = df["payment_method"].fillna("Unknown")
df["segment"] = df["segment"].fillna("Consumer")                   # mode
df["customer_rating_missing"] = df["customer_rating"].isna()       # keep flag; do NOT impute ratings
df["delivery_days"] = df["delivery_days"].astype(int)
quality["clean_rows"] = len(df)
print("Rows after cleaning:", len(df))

# ------------------------------------------------------------------ 3. FEATURES
df["year"] = df.order_date.dt.year
df["month"] = df.order_date.dt.month
df["year_month"] = df.order_date.dt.to_period("M").dt.to_timestamp()
df["month_name"] = df.order_date.dt.strftime("%b")
df["weekday"] = df.order_date.dt.day_name()
df["is_festive"] = df.month.isin([10, 11])
df["is_returned"] = (df.returned == "Yes").astype(int)
df["discount_band"] = pd.cut(df.discount_pct, [-1, 0, 10, 20, 30, 40, 100],
                             labels=["0%", "1-10%", "11-20%", "21-30%", "31-40%", "41%+"])
df["delivery_band"] = pd.cut(df.delivery_days, [0, 2, 4, 6, 20], labels=["1-2d", "3-4d", "5-6d", "7d+"])
df.to_csv(PROC / "ecommerce_orders_clean.csv", index=False)

# ------------------------------------------------------------------ 4. DESCRIPTIVE STATS
print("\n=== 3. DESCRIPTIVE STATISTICS ===")
num = ["unit_price_inr", "quantity", "discount_pct", "delivery_days", "customer_rating", "sales_inr", "profit_inr"]
desc = df[num].describe().T.round(2)
print(desc.to_string())
desc.to_csv(TAB / "descriptive_stats.csv")

kept = df[df.is_returned == 0]
total_sales, total_profit = df.sales_inr.sum(), df.profit_inr.sum()
overall_margin = total_profit / total_sales * 100
return_rate = df.is_returned.mean() * 100
print(f"\nTotal orders {len(df):,} | Net sales ₹{total_sales/1e7:.2f} Cr | Profit ₹{total_profit/1e5:.1f} L "
      f"| Margin {overall_margin:.1f}% | Return rate {return_rate:.1f}%")

# ------------------------------------------------------------------ 5. AGGREGATIONS
def agg(by):
    g = df.groupby(by, observed=True).agg(orders=("order_id", "count"), sales=("sales_inr", "sum"),
                                          profit=("profit_inr", "sum"), return_rate=("is_returned", "mean"),
                                          avg_rating=("customer_rating", "mean"),
                                          avg_delivery=("delivery_days", "mean"),
                                          avg_discount=("discount_pct", "mean"))
    g["margin_pct"] = g.profit / g.sales * 100
    g["return_rate"] *= 100
    return g.round(2)

by_cat, by_pay, by_disc = agg("category"), agg("payment_method"), agg("discount_band")
by_city, by_region, by_tier = agg("city"), agg("region"), agg("city_tier")
by_month, by_year, by_deliv = agg("year_month"), agg("year"), agg("delivery_band")
by_fest, by_seg = agg("is_festive"), agg("segment")
for name, t in dict(category=by_cat, payment=by_pay, discount=by_disc, city=by_city, region=by_region,
                    tier=by_tier, year=by_year, delivery=by_deliv, segment=by_seg).items():
    t.to_csv(TAB / f"summary_by_{name}.csv")
by_moy = df.groupby("month").sales_inr.sum()

# ------------------------------------------------------------------ 6. CHARTS
print("\n=== 4. CHARTS ===")
# 01 monthly revenue trend
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(by_month.index, by_month.sales, color=C["main"], lw=2, marker="o", ms=3.5)
fest = by_month[by_month.index.month.isin([10, 11])]
ax.scatter(fest.index, fest.sales, color=C["accent"], s=55, zorder=3, label="Oct–Nov festive season")
ax.yaxis.set_major_formatter(lakh); ax.set_title("Monthly Net Sales (Jan 2023 – Dec 2025)")
ax.set_ylabel("Net sales"); ax.legend(frameon=False)
save(fig, "01_monthly_sales_trend.png")

# 02 category: sales vs margin
c = by_cat.sort_values("sales")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
axes[0].barh(c.index, c.sales, color=C["main"]); axes[0].xaxis.set_major_formatter(lakh)
axes[0].set_title("Net Sales by Category")
cols = [C["good"] if m > 10 else C["bad"] for m in c.margin_pct]
axes[1].barh(c.index, c.margin_pct, color=cols); axes[1].set_title("Profit Margin (%) by Category")
for y, m in enumerate(c.margin_pct): axes[1].text(m + .3, y, f"{m:.1f}%", va="center", fontsize=9)
save(fig, "02_category_sales_vs_margin.png")

# 03 discount vs margin
d = by_disc
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.bar(d.index.astype(str), d.margin_pct, color=[C["good"] if m > 0 else C["bad"] for m in d.margin_pct])
ax.axhline(0, color="black", lw=.8)
for i, m in enumerate(d.margin_pct): ax.text(i, m + (.4 if m >= 0 else -1.2), f"{m:.1f}%", ha="center", fontsize=9)
ax.set_title("Profit Margin by Discount Band"); ax.set_xlabel("Discount offered"); ax.set_ylabel("Profit margin (%)")
save(fig, "03_discount_vs_margin.png")

# 04 payment method returns
p = by_pay.sort_values("return_rate")
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.barh(p.index, p.return_rate, color=[C["bad"] if i == "Cash on Delivery" else C["grey"] for i in p.index])
for y, v in enumerate(p.return_rate): ax.text(v + .1, y, f"{v:.1f}%", va="center", fontsize=9)
ax.axvline(return_rate, color=C["accent"], ls="--", label=f"Overall {return_rate:.1f}%"); ax.legend(frameon=False)
ax.set_title("Return Rate by Payment Method"); ax.set_xlabel("Return rate (%)")
save(fig, "04_return_rate_by_payment.png")

# 05 delivery days vs rating
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].bar(by_deliv.index.astype(str), by_deliv.avg_rating, color=C["main"])
axes[0].set_ylim(1, 5); axes[0].set_title("Avg Rating by Delivery Time"); axes[0].set_ylabel("Avg rating (1–5)")
for i, v in enumerate(by_deliv.avg_rating): axes[0].text(i, v + .05, f"{v:.2f}", ha="center", fontsize=9)
axes[1].bar(by_tier.index, by_tier.avg_delivery, color=[C["main"], C["accent"], C["bad"]][:len(by_tier)])
axes[1].set_title("Avg Delivery Days by City Tier"); axes[1].set_ylabel("Days")
for i, v in enumerate(by_tier.avg_delivery): axes[1].text(i, v + .05, f"{v:.1f}", ha="center", fontsize=9)
save(fig, "05_delivery_vs_rating.png")

# 06 top cities
tc = by_city.sort_values("sales", ascending=False).head(10).sort_values("sales")
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.barh(tc.index, tc.sales, color=C["main"]); ax.xaxis.set_major_formatter(lakh)
ax.set_title("Top 10 Cities by Net Sales")
save(fig, "06_top_cities.png")

# 07 seasonality heatmap
pv = df.pivot_table(index="year", columns="month", values="sales_inr", aggfunc="sum")
fig, ax = plt.subplots(figsize=(11, 3.2))
im = ax.imshow(pv.values / 1e5, cmap="YlOrRd", aspect="auto")
ax.set_xticks(range(12)); ax.set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
ax.set_yticks(range(len(pv))); ax.set_yticklabels(pv.index); ax.grid(False)
for i in range(pv.shape[0]):
    for j in range(12): ax.text(j, i, f"{pv.values[i, j]/1e5:.0f}", ha="center", va="center", fontsize=8)
ax.set_title("Net Sales Heatmap (₹ Lakh) – Year × Month"); fig.colorbar(im, ax=ax, label="₹ Lakh")
save(fig, "07_seasonality_heatmap.png")

# 08 correlation
cm = df[["unit_price_inr", "quantity", "discount_pct", "delivery_days", "customer_rating",
         "is_returned", "sales_inr", "profit_inr"]].corr()
fig, ax = plt.subplots(figsize=(7.5, 6))
im = ax.imshow(cm, cmap="coolwarm", vmin=-1, vmax=1); ax.grid(False)
ax.set_xticks(range(len(cm))); ax.set_xticklabels(cm.columns, rotation=45, ha="right")
ax.set_yticks(range(len(cm))); ax.set_yticklabels(cm.columns)
for i in range(len(cm)):
    for j in range(len(cm)): ax.text(j, i, f"{cm.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
ax.set_title("Correlation Matrix"); fig.colorbar(im, ax=ax, shrink=.8)
save(fig, "08_correlation_matrix.png")

# 09 distributions
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
axes[0].hist(np.log10(df.unit_price_inr), bins=30, color=C["main"]); axes[0].set_title("Unit Price (log10 ₹)")
axes[1].hist(df.discount_pct, bins=10, color=C["accent"]); axes[1].set_title("Discount %")
axes[2].hist(df.customer_rating.dropna(), bins=[.5, 1.5, 2.5, 3.5, 4.5, 5.5], color=C["good"]); axes[2].set_title("Customer Rating")
save(fig, "09_distributions.png")

# 10 payment mix + segment
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].pie(by_pay.orders, labels=by_pay.index, autopct="%1.0f%%", startangle=90,
            colors=["#1f4e79", "#e07a1f", "#2e8b57", "#c0392b", "#8d99a6", "#7d5ba6", "#bbb"][:len(by_pay)])
axes[0].set_title("Orders by Payment Method")
axes[1].bar(by_region.index, by_region.sales, color=C["main"]); axes[1].yaxis.set_major_formatter(lakh)
axes[1].set_title("Net Sales by Region")
save(fig, "10_payment_mix_and_region.png")

# 11 category x discount margin heatmap (insight support)
cd = df.pivot_table(index="category", columns="discount_band", values="profit_inr", aggfunc="sum", observed=True) \
       / df.pivot_table(index="category", columns="discount_band", values="sales_inr", aggfunc="sum", observed=True) * 100
fig, ax = plt.subplots(figsize=(9, 4.5))
im = ax.imshow(cd.values, cmap="RdYlGn", vmin=-40, vmax=40, aspect="auto"); ax.grid(False)
ax.set_xticks(range(cd.shape[1])); ax.set_xticklabels(cd.columns.astype(str))
ax.set_yticks(range(cd.shape[0])); ax.set_yticklabels(cd.index)
for i in range(cd.shape[0]):
    for j in range(cd.shape[1]): ax.text(j, i, f"{cd.values[i, j]:.0f}%", ha="center", va="center", fontsize=8)
ax.set_title("Profit Margin (%) – Category × Discount Band"); fig.colorbar(im, ax=ax)
save(fig, "11_category_discount_margin_heatmap.png")

# 12 KPI dashboard
fig = plt.figure(figsize=(14, 8))
gs = fig.add_gridspec(3, 4, height_ratios=[.55, 1.6, 1.6])
kpis = [("Orders", f"{len(df):,}"), ("Net Sales", f"₹{total_sales/1e7:.2f} Cr"),
        ("Profit Margin", f"{overall_margin:.1f}%"), ("Return Rate", f"{return_rate:.1f}%")]
for i, (k, v) in enumerate(kpis):
    a = fig.add_subplot(gs[0, i]); a.axis("off")
    a.text(.5, .62, v, ha="center", fontsize=22, fontweight="bold", color=C["main"])
    a.text(.5, .15, k, ha="center", fontsize=11, color=C["grey"])
a = fig.add_subplot(gs[1, :]); a.plot(by_month.index, by_month.sales, color=C["main"], lw=2)
a.scatter(fest.index, fest.sales, color=C["accent"], zorder=3); a.yaxis.set_major_formatter(lakh); a.set_title("Monthly Net Sales")
a = fig.add_subplot(gs[2, :2]); a.barh(c.index, c.margin_pct, color=cols); a.set_title("Margin % by Category")
a = fig.add_subplot(gs[2, 2:]); a.barh(p.index, p.return_rate, color=[C["bad"] if i == "Cash on Delivery" else C["grey"] for i in p.index])
a.set_title("Return Rate % by Payment")
fig.suptitle("Indian E-commerce – Executive Dashboard (2023–2025)", fontsize=15, fontweight="bold")
save(fig, "12_executive_dashboard.png")

# ------------------------------------------------------------------ 7. KEY FINDINGS
print("\n=== 5. KEY FINDINGS ===")
festive_share = by_fest.loc[True, "sales"] / total_sales * 100
fest_months_avg = by_month[by_month.index.month.isin([10, 11])].sales.mean()
other_avg = by_month[~by_month.index.month.isin([10, 11])].sales.mean()
yoy = by_year.sales.pct_change().dropna() * 100
elec, fash = by_cat.loc["Electronics"], by_cat.loc["Fashion"]
top_cat_sales = by_cat.sales.idxmax()
hi_disc_orders = df[df.discount_pct >= 40]
lo_disc = df[df.discount_pct <= 20]
hi_disc_margin = hi_disc_orders.profit_inr.sum() / hi_disc_orders.sales_inr.sum() * 100
lo_disc_margin = lo_disc.profit_inr.sum() / lo_disc.sales_inr.sum() * 100
cod = by_pay.loc["Cash on Delivery"]; upi = by_pay.loc["UPI"]
loss_from_returns = -df[df.is_returned == 1].profit_inr.sum()
cod_loss = -df[(df.is_returned == 1) & (df.payment_method == "Cash on Delivery")].profit_inr.sum()
fast, slow = by_deliv.iloc[0], by_deliv.iloc[-1]
metro_share = by_tier.loc["Metro", "sales"] / total_sales * 100
top5 = by_city.sales.sort_values(ascending=False).head(5)
loss_orders = (df.profit_inr < 0).mean() * 100
margin_by_fest = by_fest.margin_pct

findings = {
    "overview": dict(orders=len(df), net_sales_cr=round(total_sales / 1e7, 2), profit_lakh=round(total_profit / 1e5, 1),
                     margin_pct=round(overall_margin, 1), return_rate_pct=round(return_rate, 1),
                     avg_order_value=round(kept.sales_inr.mean(), 0)),
    "data_quality": quality,
    "F1_seasonality": dict(festive_share_of_sales_pct=round(festive_share, 1),
                           festive_month_vs_other_month_multiple=round(fest_months_avg / other_avg, 2),
                           yoy_growth_pct=yoy.round(1).to_dict(),
                           festive_margin_pct=round(margin_by_fest.get(True, np.nan), 1),
                           non_festive_margin_pct=round(margin_by_fest.get(False, np.nan), 1)),
    "F2_category": dict(top_category_by_sales=top_cat_sales,
                        electronics_sales_share_pct=round(elec.sales / total_sales * 100, 1),
                        electronics_margin_pct=round(elec.margin_pct, 1),
                        margin_by_category=by_cat.margin_pct.sort_values(ascending=False).to_dict(),
                        sales_by_category_lakh=(by_cat.sales / 1e5).round(1).sort_values(ascending=False).to_dict()),
    "F3_discount": dict(margin_by_band=by_disc.margin_pct.to_dict(),
                        margin_discount_gt40=round(hi_disc_margin, 1), margin_discount_le20=round(lo_disc_margin, 1),
                        share_of_orders_discount_ge40_pct=round(len(hi_disc_orders) / len(df) * 100, 1),
                        loss_making_orders_pct=round(loss_orders, 1)),
    "F4_returns": dict(cod_return_rate=round(cod.return_rate, 1), upi_return_rate=round(upi.return_rate, 1),
                       overall_return_rate=round(return_rate, 1),
                       cod_order_share_pct=round(cod.orders / len(df) * 100, 1),
                       return_rate_by_category=by_cat.return_rate.to_dict(),
                       total_return_loss_lakh=round(loss_from_returns / 1e5, 2),
                       cod_return_loss_lakh=round(cod_loss / 1e5, 2)),
    "F5_delivery_geo": dict(rating_fast=round(fast.avg_rating, 2), rating_slow=round(slow.avg_rating, 2),
                            return_rate_fast=round(fast.return_rate, 1), return_rate_slow=round(slow.return_rate, 1),
                            avg_delivery_by_tier=by_tier.avg_delivery.to_dict(),
                            metro_share_of_sales_pct=round(metro_share, 1),
                            top5_cities_share_pct=round(top5.sum() / total_sales * 100, 1),
                            top5_cities=top5.index.tolist(), margin_by_tier=by_tier.margin_pct.to_dict(),
                            orders_share_by_tier_pct=(by_tier.orders / len(df) * 100).round(1).to_dict(),
                            region_sales_share_pct=(by_region.sales / total_sales * 100).round(1).to_dict()),
}
def _clean(o):
    if isinstance(o, dict): return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (np.floating, np.integer)): return o.item()
    return o
(ROOT / "outputs" / "key_findings.json").write_text(json.dumps(_clean(findings), indent=2))
print(json.dumps(_clean(findings), indent=2))
print("\nDone.")
