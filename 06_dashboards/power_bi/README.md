#  Olist E-Commerce Dashboard (Power BI)

An interactive, three-page Business Intelligence report built in **Microsoft Power BI Desktop** on the Olist Brazilian e-commerce dataset (2017–2018). It covers revenue performance, delivery delays by region, and the link between delivery speed, product categories, and customer satisfaction.

**Headline numbers:** R$ 13.18M revenue · 96,203 orders · AOV R$ 137.00 · 6.79% late delivery rate · 4.16 average review score.

---

## Data Model (Star Schema)

Source files are in `clean_csv/` and loaded as six tables:

| Table | Role | Key columns |
|---|---|---|
| `Fact_Orders` | Fact (one row per order item) | `order_key`, `order_id`, `order_item_id`, `price`, `freight_value`, `delivery_days`, `delay_days`, `estimated_delivery_days`, `seller_handover_days`, `is_late`, `review_score`, `distance_km`, `order_status`, plus foreign keys `date_key`, `time_key`, `customer_key`, `seller_key`, `product_key` |
| `Dim_Customer` | Dimension | `customer_key`, `customer_city`, `customer_state`, `customer_region`, plus the calculated column `Full_State_Brazil` |
| `Dim_Product` | Dimension | `product_key`, `product_category`, weight and size attributes |
| `Dim_Seller` | Dimension | `seller_key`, `seller_city`, `seller_state` |
| `Dim_Date` | Dimension | `date_key`, `full_date`, `year`, `quarter`, `month`, `month_name`, `day_name`, `is_weekend`, plus the calculated column `Month Start` |
| `Dim_Time` | Dimension | `time_key`, `hour`, `time_period` |

Each dimension relates to `Fact_Orders` one-to-many on its key. DAX measures are kept in a dedicated `_Measures` table.

> **Granularity note:** `Fact_Orders` is at order-item level, so every order-level KPI (orders, late rate, average delivery days, average review score) is calculated with each `order_id` counted once. This matches the project definition (Stage 1 and the warehouse notes). Averaging over item rows would give different values: 11.99 delivery days instead of 12.07, and a 4.08 review score instead of 4.16. `Total Revenue` is a plain `SUM` of `price` because price is stored per item.

---

##  Geographic Disambiguation (`Full_State_Brazil`)

Brazilian state codes are two letters, and many of them are also US state abbreviations (e.g. `AL` → Alabama, `PA` → Pennsylvania, `MA` → Massachusetts, `SC` → South Carolina, `MS` → Mississippi, `MT` → Montana). Azure Maps can therefore place Brazilian data in the wrong country. The calculated column below in `Dim_Customer` converts each code to a full state name followed by `, Brazil`, so the map geocodes every state correctly. It is used as the location field on the **Late Delivery Rate by State** map.

```dax
Full_State_Brazil =
SWITCH(
    TRIM('Dim_Customer'[customer_state]),
    "SP", "São Paulo, Brazil",
    "RJ", "Rio de Janeiro, Brazil",
    "MG", "Minas Gerais, Brazil",
    "RS", "Rio Grande do Sul, Brazil",
    "PR", "Paraná, Brazil",
    "SC", "Santa Catarina, Brazil",
    "BA", "Bahia, Brazil",
    "DF", "Distrito Federal, Brazil",
    "ES", "Espírito Santo, Brazil",
    "GO", "Goiás, Brazil",
    "PE", "Pernambuco, Brazil",
    "CE", "Ceará, Brazil",
    "PA", "Pará, Brazil",
    "MT", "Mato Grosso, Brazil",
    "MA", "Maranhão, Brazil",
    "MS", "Mato Grosso do Sul, Brazil",
    "PB", "Paraíba, Brazil",
    "PI", "Piauí, Brazil",
    "RN", "Rio Grande do Norte, Brazil",
    "AL", "Alagoas, Brazil",
    "SE", "Sergipe, Brazil",
    "TO", "Tocantins, Brazil",
    "RO", "Rondônia, Brazil",
    "AM", "Amazonas, Brazil",
    "AC", "Acre, Brazil",
    "AP", "Amapá, Brazil",
    "RR", "Roraima, Brazil",
    "Brazil"
)
```

---

##  Month Start (`Dim_Date` calculated column)

First day of each month. It is the x-axis of the **Monthly Revenue & Orders Trend** chart, so each month appears as one continuous, chronologically sorted point.

```dax
Month Start =
DATE(
    YEAR('Dim_Date'[full_date]),
    MONTH('Dim_Date'[full_date]),
    1
)
```

---

##  Core Measures

```dax
Total Orders = DISTINCTCOUNT('Fact_Orders'[order_id])

Total Revenue = SUM('Fact_Orders'[price])

AOV = DIVIDE([Total Revenue], [Total Orders], 0)

Late Orders =
CALCULATE(
    [Total Orders],
    'Fact_Orders'[is_late] = TRUE()
)

Late Rate = DIVIDE([Late Orders], [Total Orders], 0)

Late Rate (min 100 orders) =
IF(
    [Total Orders] >= 100,
    [Late Rate],
    BLANK()
)

-- Order-level averages: each order counts once, even if it has several items
Avg Delivery Days =
AVERAGEX(
    VALUES('Fact_Orders'[order_id]),
    CALCULATE(MAX('Fact_Orders'[delivery_days]))
)

Avg Review Score =
AVERAGEX(
    VALUES('Fact_Orders'[order_id]),
    CALCULATE(AVERAGE('Fact_Orders'[review_score]))
)
```

> **Small-sample control:** `Late Rate (min 100 orders)` returns blank when a state or category has fewer than 100 orders. With very few orders, a single late delivery swings the rate sharply (1 late order out of 2 is 50%), which would distort regional comparisons. It drives the two Top 10 bar charts (states and categories); the map uses the plain `Late Rate`. Three states fall below the threshold: `RR` (40 orders), `AP` (67), and `AC` (80).

> `is_late` is stored as `True/False` in the CSV. If your model types it as a whole number instead, use `= 1`.

---

##  Report Pages

All pages share the **year** and **customer_state** slicers and a *Key Insight* text box.

### Page 1 — Executive Overview
*Question: How is the business growing, and what drives revenue?*

* **KPI cards:** Total Revenue, Total Orders, AOV, Late Rate.
* **Monthly Revenue & Orders Trend** (column + line combo, x-axis = `Month Start`): revenue grew through 2017, peaked in **November 2017 (Black Friday, ≈ R$ 0.99M)**, then stayed around R$ 0.83–0.98M per month in 2018.
* **Top 10 Categories by Revenue** (bar): led by `health_beauty` (R$ 1.23M), `watches_gifts` (R$ 1.16M), and `bed_bath_table` (R$ 1.02M).

### Page 2 — Geographic Delays
*Question: Where are late deliveries concentrated?*

* **KPI cards:** Late Rate, Late Orders, Avg Delivery Days, Avg Review Score.
* **Late Delivery Rate by State** (Azure Map, located with `Full_State_Brazil` so Brazilian states are not confused with US ones, bubble size = `Late Rate`).
* **Top 10 States by Late Delivery Rate** (bar, uses `Late Rate (min 100 orders)`): `AL` 21.46%, `MA` 17.53%, `SE` 15.36%, `PI` 13.89%, `CE` 13.83%, all well above the 6.79% national average. States with fewer than 100 orders are excluded.
* **Insight:** delays cluster in the north and northeast, where transit distances are longer.

### Page 3 — Product & Sellers
*Question: How do delivery speed and product category relate to customer satisfaction?*

* **KPI cards:** Active Sellers (distinct `seller_key` in `Fact_Orders`, 2,945), Active Products (distinct `product_key`, 32,079), Avg Review Score, Avg Delivery Days.
* **Delivery Speed vs. Customer Review Score by Category** (scatter, bubble size = `Total Orders`): categories with longer average delivery times tend to have lower review scores.
* **Top 10 Product Categories by Late Delivery Rate** (bar, uses `Late Rate (min 100 orders)`): led by `audio` (≈ 12%), `home_confort`, and `fashion_underwear_beach`.

---

##  Theme

`olist_full_auto_theme.json` ("Olist Dark Navy Complete Master Theme") applies a dark navy background (`#0B132B`) with cyan, orange, and teal data colors. It styles cards, slicers, shapes, and text boxes consistently across all pages.

To apply it manually: **View → Themes → Browse for themes** and select the JSON file.

---

##  Local Setup

1. Unzip `clean_csv.zip` so the `clean_csv/` folder (six CSV files) sits on your machine.
2. Open `Olist_dashboard.pbix` in **Power BI Desktop**.
3. Go to **Home → Transform data → Data source settings**, choose **Change Source…** for each of the six CSV sources, and point it to the matching file in your local `clean_csv/` folder.
4. Click **Refresh** on the Home ribbon.
