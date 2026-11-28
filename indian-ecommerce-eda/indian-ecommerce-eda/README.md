# Indian E-commerce Sales — Exploratory Data Analysis

**Data Analyst Intern · Project 1 (Beginner)** · Python · Pandas · Matplotlib

A complete EDA of 12,000 Indian e-commerce orders (2023–2025) covering cleaning, feature engineering,
12 visualisations, and a business report with **5 key findings and recommendations**.

## Headline results
| Metric | Value |
|---|---|
| Net sales | ₹5.07 Cr |
| Profit margin | 25.4 % |
| Return rate | 9.0 % |
| YoY growth | ~23 % |

**Five findings:** (1) Oct–Nov festive season = 25 % of sales but margin drops 27 % → 20.7 %; (2) Electronics = 63 % of sales at only 15.7 % margin;
(3) discounts above 30 % make orders loss-making; (4) COD returns 14.9 % vs UPI 7.3 %; (5) slow Tier-3 delivery lowers ratings (3.94 → 3.16) and raises returns.
Full detail: [`reports/business_insight_report.md`](reports/business_insight_report.md).

## Dataset — important note
The Kaggle datasets (NSE 500 / Superstore) need an internet login and could not be downloaded in the build environment, so
`src/generate_dataset.py` creates a **synthetic Indian e-commerce dataset** (seed 42) with realistic Indian cities, tiers, UPI/COD payments,
festive-season spikes and deliberate data-quality problems (duplicates, nulls, bad values) to practise cleaning.
**Findings are illustrative, not real market facts.**
To use real data, put your CSV in `data/raw/`, rename the file/columns to match, and re-run `src/eda_analysis.py`.

## Project structure
```
indian-ecommerce-eda/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/ecommerce_orders_raw.csv          # 12,080 rows, with data issues
│   └── processed/ecommerce_orders_clean.csv  # 12,000 rows, cleaned + engineered features
├── src/
│   ├── generate_dataset.py                   # builds the raw dataset
│   └── eda_analysis.py                       # clean → analyse → charts → findings
├── dashboard/ecommerce_dashboard.html        # interactive dashboard (open in browser)
├── powerbi/                                  # Power BI data, DAX measures, theme, guide
├── notebooks/EDA.ipynb                       # same analysis as a notebook
├── outputs/
│   ├── figures/                              # 12 PNG charts incl. executive dashboard
│   ├── tables/                               # summary CSVs (by category, city, payment ...)
│   └── key_findings.json                     # all numbers used in the report
└── reports/business_insight_report.md        # final report
```

## How to run
```bash
pip install -r requirements.txt
python src/generate_dataset.py     # optional – raw CSV already included
python src/eda_analysis.py         # regenerates cleaned data, tables, charts, key_findings.json
jupyter notebook notebooks/EDA.ipynb   # optional, interactive version
```

## Interactive dashboard
Open **`dashboard/ecommerce_dashboard.html`** by double-clicking it (any browser, works offline).
3 pages (Executive Overview, Profit & Discounts, Returns & Delivery), slicers for year/region/category/payment,
and click-to-cross-filter on bars. Rebuild with `python src/build_dashboard.py`.
A Power BI starter kit (data, DAX, theme, guide) is in `powerbi/`.

## Methodology
1. **Inspect** – shape, dtypes, missing values, duplicates.
2. **Clean** – drop 80 duplicates, fix city casing, handle invalid/missing values (median by tier, mode, "Unknown"; ratings left as NaN).
3. **Feature engineering** – year/month, festive flag, discount bands, delivery bands, return flag.
4. **Analyse** – group-by aggregations (sales, profit, margin, return rate, rating) by category, city, tier, region, payment, discount, month.
5. **Visualise** – trends, bars, heatmaps, histograms, correlation matrix, KPI dashboard.
6. **Report** – five findings, each with evidence, chart and recommendation.

## Charts
| File | Purpose |
|---|---|
| 01_monthly_sales_trend | Sales trend + festive months |
| 02_category_sales_vs_margin | Revenue vs margin per category |
| 03_discount_vs_margin | Margin by discount band |
| 04_return_rate_by_payment | COD vs others |
| 05_delivery_vs_rating | Delivery time impact |
| 06_top_cities | Top 10 cities |
| 07_seasonality_heatmap | Year × month sales |
| 08_correlation_matrix | Numeric correlations |
| 09_distributions | Price, discount, rating |
| 10_payment_mix_and_region | Payment & region mix |
| 11_category_discount_margin_heatmap | Where discounts hurt most |
| 12_executive_dashboard | KPI dashboard |

## Weekly milestones
| Week | Work done |
|---|---|
| 1 | Environment setup, requirements, dataset creation, data inspection |
| 2 | Cleaning, feature engineering, aggregations, charts |
| 3 | Testing/debugging, margin-model recalibration, notebook validation, AI-assisted code review |
| 4 | Final report, README, packaging |

## Skills demonstrated
Pandas (cleaning, groupby, pivot, cut), Matplotlib (multi-panel layouts, heatmaps, annotations), business storytelling, reproducible project structure.

## Future work
Customer RFM segmentation, return-prediction model, Power BI / Tableau dashboard, run on real Superstore data.
