# Olist Delivery Dashboard (Stage 6 - Python)

Interactive dashboard built with Streamlit + Plotly on the cleaned Olist data (96,203 delivered orders).

## How to run
```
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501

## Files
- `app.py`  the whole dashboard (one file, commented step by step)
- `data/`   the CSV files from Stage 4
- `requirements.txt`  the libraries to install

## What is inside
- **Filters (sidebar):** date, region, state, product category, route (same state or not)
- **KPIs:** total orders, revenue, average order value, late orders, late rate, average freight
- **Tabs:** Overview, Where, When, Why, Categories, Sellers