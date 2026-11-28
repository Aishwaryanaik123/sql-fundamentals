# Power BI Dashboard – Build Guide (~45 min)

Files in this folder: `orders_for_powerbi.csv` (data), `dax_measures.txt` (formulas), `theme.json` (colours).

## Step 1 – Install & load data
1. Install **Power BI Desktop** (free, Microsoft Store) – Windows only.
2. Home → **Get data → Text/CSV** → choose `orders_for_powerbi.csv` → **Transform Data**.
3. In Power Query check types: `order_date` = Date, `sales_inr`, `profit_inr` = Decimal, `discount_pct`, `delivery_days`, `customer_rating` = Decimal/Whole. Click **Close & Apply**.

## Step 2 – Model
1. Modeling → **New table** → paste the `Date` table code from `dax_measures.txt`.
2. Model view → drag `Date[Date]` to `orders_for_powerbi[order_date]` (many-to-one).
3. Sort `Date[Month]` by `Month No`; sort `discount_band` by `discount_band_order`; sort `delivery_band` by `delivery_band_order` (Column tools → Sort by column).
4. Create every measure from `dax_measures.txt` (Modeling → New measure).

## Step 3 – Theme
View → Themes → **Browse for themes** → select `theme.json`.

## Step 4 – Page 1: "Executive Overview"
Canvas: Insert a title text box: *Indian E-commerce Performance 2023–2025*.

| Position | Visual | Fields |
|---|---|---|
| Top row, 5 cards | **Card** ×5 | Total Sales, Total Profit, Profit Margin %, Total Orders, Return Rate % |
| Middle left (wide) | **Line chart** | X: Date[Year-Month], Y: Total Sales |
| Middle right | **Clustered bar** | Axis: category, Values: Total Sales; add `Profit Margin %` as tooltip |
| Bottom left | **Bar chart** | Axis: city (Top 10 by Total Sales via Filters pane), Values: Total Sales |
| Bottom right | **Donut** | Legend: payment_method, Values: Total Orders |
| Left side | **Slicers** | Date[Year], region, category, segment (use Tile/dropdown style) |

## Step 5 – Page 2: "Profit & Discounts" (Findings 1–3)
- **Column chart:** Axis `discount_band`, Values `Profit Margin %` → Format → Colors → conditional (red if negative).
- **Matrix heatmap:** Rows `category`, Columns `discount_band`, Values `Profit Margin %` → Cell elements → Background colour (red-yellow-green).
- **Clustered column:** Axis `season`, Values `Profit Margin %` and `Avg Discount %`.
- **Card:** Festive Sales Share %, Loss-Making Orders %.

## Step 6 – Page 3: "Returns & Delivery" (Findings 4–5)
- **Bar chart:** Axis `payment_method`, Values `Return Rate %` (highlight Cash on Delivery in red).
- **Column chart:** Axis `category`, Values `Return Rate %`.
- **Column chart:** Axis `delivery_band`, Values `Avg Rating`.
- **Clustered column:** Axis `city_tier`, Values `Avg Delivery Days`.
- **Filled map or bar:** `state` vs `Total Sales`.

## Step 7 – Make it look professional
- Every visual gets a clear **title** that states the insight (e.g. "Discounts above 30% turn loss-making").
- Same colours everywhere: blue = normal, orange = highlight, red = bad.
- Align and evenly space visuals (Format → Align / Distribute).
- Add navigation: Insert → Buttons → **Page navigator**.
- Rename pages: Executive Overview / Profit & Discounts / Returns & Delivery.
- Hide gridlines clutter and keep fonts at 10–12 pt.

## Step 8 – Save & submit
File → Save as `Ecommerce_Dashboard.pbix`. Also export a PDF (File → Export → PDF) and take screenshots for backup.
Add `Ecommerce_Dashboard.pbix` to a new `powerbi/` entry in the README.

## Sanity check numbers (should match the Python results)
Total Sales ≈ ₹5.07 Cr | Margin 25.4% | Orders 12,000 | Return rate 9.0% | COD return 14.9% | UPI 7.3%
