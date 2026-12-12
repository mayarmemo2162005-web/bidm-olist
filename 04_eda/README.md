# Stage 4: Data Analysis with Python (EDA)

** Olist E-Commerce | Folder `04_eda`**

This stage analyses the data warehouse with Python: distributions, trends, relationships, statistical tests, and a clean feature table for data mining (Stage 5). It answers analytical objectives 1 to 4 of the Stage 1 document.

**Problem in one line:** late deliveries pull review scores down, and lateness is not spread evenly across Brazil.

---

## 1. What is in this folder

```
04_eda/
├── Stage4_Data_Analysis.ipynb     main notebook (all code, charts and comments)
├── README.md                      this file
├── data/
│   └── star_items.csv             cached copy of the warehouse pull (created on the first successful run)
└── outputs/
    ├── orders_features.csv        features for Stage 5
    ├── orders_clean.csv           full order-level table
    ├── state_summary.csv          state KPIs (reference values to check dashboards)
    ├── monthly_summary.csv        monthly KPIs (reference values to check dashboards)
    ├── seller_summary.csv         seller KPIs
    ├── key_findings.md            headline results (for the report)
    └── figures/                   11 charts as PNG
```

## 2. How to run it

**Requirements:** Python 3.10+, VS Code with the Python and Jupyter extensions, SQL Server with the warehouse restored, and *ODBC Driver 18 for SQL Server*.

**Install the libraries (once):**

```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn sqlalchemy pyodbc ipykernel
```

**Run:**
1. Open the notebook and select the Python interpreter where the libraries are installed.
2. In section 1, set `SERVER` and `DATABASE` to your own SQL Server instance and warehouse name.
3. Click **Restart**, then **Run All**. It takes a few minutes.

**No database on your machine?** If the connection fails, the notebook reads `data/star_items.csv` instead. Ask the stage owner for that file and place it in `data/`. Without the database and without the cache, the notebook stops with a clear error message.

## 3. What the notebook does

| Section | Content |
|---|---|
| 1. Setup and loading | Connects to the warehouse and joins the fact table with all 5 dimensions into one table |
| 2. Order-level table and checks | Builds one row per order and reconciles it with the raw CSV numbers |
| 3. Data quality | Missing values, duplicates, outliers, distance fix |
| 4. Distributions and KPIs | Objective 1: size of the delay problem |
| 5. Trends | Monthly orders, late rate, delivery time, reviews |
| 6. Where | Regions, states, cities (late rate and late-order counts) |
| 7. When | Hour, weekday, weekend, season |
| 8. Promise vs reality | Are the estimated delivery dates realistic? |
| 9. Sellers | Handover time and concentration of late orders |
| 10. Drivers | Correlations, distance and weight bands, categories, logistic regression |
| 11. Customer impact | Review score vs delay, with statistical tests |
| 12. Features for mining | Builds `orders_features.csv` |
| 13. Key findings | Headline numbers, saved to `key_findings.md` |

Each result is followed by a short comment explaining what it means.

## 4. Definitions and decisions

| Topic | Decision |
|---|---|
| Analysis population | Delivered orders with a delivery date, purchased Jan 2017 to Aug 2018: **96,203 orders** (109,872 item rows) |
| Grain | The fact table has one row per order item. Every KPI is calculated on the **order-level table** (one row per order), so multi-item orders are not counted twice |
| Late order | Delivered after the estimated date, compared by calendar date. **Late rate** = late orders / delivered orders |
| Revenue | Sum of item prices, **without freight** (13,179,777.95). AOV = 137.00 |
| Reviews | 643 orders have no review. They are left out of the review analysis only |
| Distance | 4 values above 4,500 km (longer than Brazil) were treated as bad coordinates. Together with 476 missing values, 480 orders (0.50%) were filled with the customer's state median |
| Outliers | Kept. They are real cases (heavy parcels, long deliveries), so medians and log scales are used |
| Region name | `Central-West` in the warehouse is shown as `Center-West`, as in the Stage 1 document |
| Seasons | Southern hemisphere (Dec to Feb = Summer). The window does not cover all seasons equally, so seasons are only a rough view |

## 5. Verification

The order-level table was reconciled with the original Olist CSV files:

| Check | Value |
|---|---|
| Item rows / orders | 109,872 / 96,203 |
| Late orders / late rate | 6,531 / 6.79% |
| Average review (all / on time / late) | 4.157 / 4.29 / 2.27 |
| Late rate by region | Northeast 12.8%, North 8.6%, Center-West 6.5%, Southeast 6.1%, South 5.9% |

**Reproducibility:** two full runs of the notebook produced output files with identical file hashes.

## 6. Outputs and who uses them

| File | Content | Used by |
|---|---|---|
| `orders_features.csv` | One row per order, target `is_late` | **Stage 5** (data mining) |
| `state_summary.csv`, `monthly_summary.csv` | State and monthly KPIs | **Stage 6** (reference values to validate dashboard numbers. Dashboards should read the warehouse directly.) |
| `key_findings.md`, `figures/` | Headline results and charts | **Stage 7** and the report |
| `seller_summary.csv` | Seller-level KPIs | Optional seller clustering |
| `orders_clean.csv` | All order-level columns | Reference |

## 7. Notes for Stage 5 (data mining)

- **Target:** `is_late`. Only information known at purchase time is included (location, distance, weight and volume, promised days, price and freight, order size, purchase time).
- **Left out on purpose (leakage):** `delivery_days`, `delay_days`, `handover_days`, `review_score`.
- **Suggested split (`time_split` column):** train on earlier orders (77,600 orders, 7.6% late), test on June to August 2018 (18,603 orders, 3.6% late). Judge each model against the baseline of its own period.
- **Metrics:** only 6.8% of orders are late, so use recall, F1 and PR-AUC instead of accuracy.
- **Expect a modest model.** Order attributes alone explain little (pseudo R-squared 0.028 in the regression). Location, month and seller behaviour matter more.
- **Correlated pairs:** weight and volume (0.78), freight ratio and revenue (-0.78), distance and promised days (0.62). Do not use both members of a pair in linear models.
- **Seller-level features** (for example a seller's past late rate) must be computed from the training period only.
- **Month** should not be used as a feature. It will not generalise to future months.

## 8. Notes for Stage 6 and 7

- **Use the same definitions in the dashboards:** late rate on distinct orders, revenue without freight, region name `Center-West`. Dashboard totals must match the table in section 5 Late rate and review averages must be calculated on distinct orders (COUNT DISTINCT order_id), not on item rows.
- **Key findings** (full list in `outputs/key_findings.md`):
  - Overall late rate is **6.8%** (6,531 of 96,203 orders).
  - Late orders score **2.27** vs **4.29** on time, and are **6.8 times** more likely to get a bad review (62.4% vs 9.2%).
  - The Northeast has the highest late rate (12.8%): **AL 21.5%, MA 17.5%, SE 15.4%**.
  - **Rio de Janeiro** has 1,495 late orders (12.1% rate), more than the whole Northeast (1,150). SP has the most late orders (1,817) because of its volume.
  - Late rate spikes in **Mar 2018 (19%), Feb 2018 (14%) and Nov 2017 (12%)**.
  - States with a tight promise relative to real delivery time are late more often (rho = -0.91).
  - Late rate rises with seller handover time, from **4.2%** (0 to 1 days) to **23.8%** (8+ days).
  - The typical order arrives **12 days early**: the problem is a small late tail, not the average.
  - Lateness is spread across sellers, not concentrated in a few.
  - The review penalty for lateness is the same in every region (about 2 points).

## 9. Limitations

- Results are correlations, not proof of cause.
- Only delivered orders are included, so the most recent months may look better than they are (slow orders had not arrived yet).
- City and seller samples are small. Use them to see where to look, not as final rankings.
- The link between promise tightness and late rate is partly built into the definition of "late".
