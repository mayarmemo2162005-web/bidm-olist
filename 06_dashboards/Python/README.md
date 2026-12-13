# Olist Delivery Dashboard

**Why do some orders arrive late in Brazil, and what can the business do about it?**

An interactive Python dashboard (Streamlit + Plotly) for the BIDM course project (Stage 6). It explores 96,203 delivered Olist orders, January 2017 to August 2018, and lets you slice the late-delivery problem by place, time, product and seller.

---

## The business problem

Olist connects small sellers to customers across Brazil. An order is **late** when it arrives after the estimated delivery date. Late deliveries hurt customer reviews, and they are not spread evenly: some regions, routes and order types suffer far more than others.

This dashboard helps a logistics or operations manager answer:

- **Where** are late orders concentrated?
- **When** do delays happen most?
- **Why** are some orders late (distance, weight, promised time, route)?
- **Who** are the sellers and categories that need attention?

## Key numbers

| KPI | Value |
|---|---|
| Delivered orders | 96,203 |
| Late orders | 6,531 |
| Late rate | 6.79% |
| Revenue | R$ 13.18M |
| Average order value | R$ 137 |

What the dashboard shows with no filters:

- **Remote regions are worse.** North and Northeast orders are late 12.1% of the time, against 6.1% for the other regions (about 2x).
- **Distance matters.** The late rate rises from 4.5% for orders under 100 km to 12.1% for orders over 2,000 km.
- **The problem is uneven over time.** Late rate peaks around the Black Friday and carnival months.

(Currency: R$ is the Brazilian real.)

## Features

**Sidebar filters** (everything updates instantly)

| Filter | Options |
|---|---|
| Purchase date | Any range between Jan 2017 and Aug 2018 |
| Region | North, Northeast, Center-West, Southeast, South |
| Customer state | All 27 states |
| Product category | 16 grouped categories |
| Route | All, same state, different state |

**KPI cards:** total orders, revenue, average order value, late orders, late rate (with the difference from the overall rate), average freight.

**Tabs**

| Tab | What you can see |
|---|---|
| Overview | Monthly revenue and late rate, late rate by region, test of the hypothesis that North and Northeast are worse |
| Where | Late rate by state, orders vs late rate, review score vs delivery days |
| When | Weekday and hour heatmap, late rate by weekday |
| Why | Late rate by distance, weight, same-state route and number of sellers |
| Categories | Top categories by revenue and by late rate |
| Sellers | Handover time vs late rate, sellers with the most late orders |

All charts are Plotly, so you can hover for exact values, zoom and download them as images.

## How to run

You need Python 3.9 or newer.

```bash
# 1. open a terminal inside this folder
# 2. install the libraries
pip install -r requirements.txt

# 3. start the dashboard
streamlit run app.py
```

Your browser opens at http://localhost:8501.

## Project structure

```
.
├── app.py                  # the whole dashboard, commented step by step
├──images                   #sample of screenshots from the dashboard
├── requirements.txt        # libraries to install
├── .streamlit/
│   └── config.toml         # colours and theme
└── data/
    ├── orders_features.csv # one row per order (Stage 4 output)
    ├── state_summary.csv   # one row per state
    ├── monthly_summary.csv # one row per month
    └── seller_summary.csv  # one row per seller
```

## How `app.py` is organised

1. Page setup
2. Load the data
3. Sidebar filters
4. KPIs
5. Tabs (Overview, Where, When, Why, Categories, Sellers)

## Data notes

- Source: the Olist Brazilian e-commerce dataset, cleaned and prepared in the earlier project stages (warehouse, ETL and EDA).
- Each row in `orders_features.csv` is one delivered order, so the late rate is calculated per order.
- The **review-by-state chart** and the **Sellers tab** use the Stage 4 summary tables. They show all orders and **do not change** with the sidebar filters.
- Late rate is `is_late` = 1 when delivery happened after the estimated date.

## Troubleshooting

| Problem | Fix |
|---|---|
| `streamlit: command not found` | Run `python -m streamlit run app.py` |
| Error about `width="stretch"` | Update Streamlit: `pip install --upgrade streamlit` |
| `FileNotFoundError: data/...` | Run the command from inside the project folder, next to `app.py` |
| Page shows "No orders match these filters" | Widen the date range or clear a filter |

## Built with

Python, Streamlit, Plotly, pandas.

---
