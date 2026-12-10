import os
import urllib.parse
import numpy as np
import pandas as pd
from sqlalchemy import create_engine

# 1. Extract: قراءة ملفات CSV من نفس الفولدر الحالي
DATA_DIR = "."

orders = pd.read_csv(os.path.join(DATA_DIR, "olist_orders_dataset.csv"))
order_items = pd.read_csv(os.path.join(DATA_DIR, "olist_order_items_dataset.csv"))
order_reviews = pd.read_csv(os.path.join(DATA_DIR, "olist_order_reviews_dataset.csv"))
customers = pd.read_csv(os.path.join(DATA_DIR, "olist_customers_dataset.csv"))
sellers = pd.read_csv(os.path.join(DATA_DIR, "olist_sellers_dataset.csv"))
products = pd.read_csv(os.path.join(DATA_DIR, "olist_products_dataset.csv"))
category_trans = pd.read_csv(os.path.join(DATA_DIR, "product_category_name_translation.csv"))
geolocation = pd.read_csv(os.path.join(DATA_DIR, "olist_geolocation_dataset.csv"))

# 2. Transform: الفلترة الزمنية (يناير 2017 - أغسطس 2018) والطلبات المسلمة فقط
date_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
for col in date_cols:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

orders_clean = orders[
    (orders["order_status"] == "delivered")
    & (orders["order_delivered_customer_date"].notna())
    & (orders["order_purchase_timestamp"] >= "2017-01-01")
    & (orders["order_purchase_timestamp"] <= "2018-08-31 23:59:59")
].copy()

print("Orders clean count (Jan 2017 - Aug 2018, delivered):", len(orders_clean))

# ترجمة فئة المنتج
products_clean = products.merge(
    category_trans,
    on="product_category_name",
    how="left",
)
products_clean["product_category"] = (
    products_clean["product_category_name_english"]
    .fillna(products_clean["product_category_name"])
    .fillna("unknown")
)

# إضافة المنطقة الجغرافية (Region) للعميل
region_map = {
    "AC": "North", "AP": "North", "AM": "North", "PA": "North",
    "RO": "North", "RR": "North", "TO": "North",
    "AL": "Northeast", "BA": "Northeast", "CE": "Northeast", "MA": "Northeast",
    "PB": "Northeast", "PE": "Northeast", "PI": "Northeast", "RN": "Northeast", "SE": "Northeast",
    "DF": "Central-West", "GO": "Central-West", "MT": "Central-West", "MS": "Central-West",
    "ES": "Southeast", "MG": "Southeast", "RJ": "Southeast", "SP": "Southeast",
    "PR": "South", "RS": "South", "SC": "South",
}
customers_clean = customers.copy()
customers_clean["customer_region"] = customers_clean["customer_state"].map(region_map).fillna("Other")

# تجميع التقييمات على مستوى order_id لتجنب التكرار
reviews_agg = (
    order_reviews.groupby("order_id", as_index=False)["review_score"]
    .mean()
)

# دمج عناصر الطلب مع الطلبات النظيفة والتقييمات والإحداثيات
fact_df = (
    order_items.merge(orders_clean, on="order_id", how="inner")
    .merge(reviews_agg, on="order_id", how="left")
    .merge(customers_clean[["customer_id", "customer_zip_code_prefix"]], on="customer_id", how="left")
    .merge(sellers[["seller_id", "seller_zip_code_prefix"]], on="seller_id", how="left")
)

geo_avg = (
    geolocation.groupby("geolocation_zip_code_prefix", as_index=False)[
        ["geolocation_lat", "geolocation_lng"]
    ]
    .mean()
)

fact_df = fact_df.merge(
    geo_avg.rename(
        columns={
            "geolocation_zip_code_prefix": "customer_zip_code_prefix",
            "geolocation_lat": "cust_lat",
            "geolocation_lng": "cust_lng",
        }
    ),
    on="customer_zip_code_prefix",
    how="left",
).merge(
    geo_avg.rename(
        columns={
            "geolocation_zip_code_prefix": "seller_zip_code_prefix",
            "geolocation_lat": "sell_lat",
            "geolocation_lng": "sell_lng",
        }
    ),
    on="seller_zip_code_prefix",
    how="left",
)

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))

fact_df["distance_km"] = haversine_km(
    fact_df["cust_lat"], fact_df["cust_lng"], fact_df["sell_lat"], fact_df["sell_lng"]
).round(2)

# حساب الأعمدة المشتقة
fact_df["delivery_days"] = (
    fact_df["order_delivered_customer_date"] - fact_df["order_purchase_timestamp"]
).dt.days

fact_df["delay_days"] = (
    fact_df["order_delivered_customer_date"] - fact_df["order_estimated_delivery_date"]
).dt.days

fact_df["estimated_delivery_days"] = (
    fact_df["order_estimated_delivery_date"] - fact_df["order_purchase_timestamp"]
).dt.days

fact_df["seller_handover_days"] = (
    fact_df["order_delivered_carrier_date"] - fact_df["order_purchase_timestamp"]
).dt.days
fact_df.loc[fact_df["seller_handover_days"] < 0, "seller_handover_days"] = np.nan

fact_df["is_late"] = (fact_df["delay_days"] > 0).astype(int)
fact_df["time_key"] = fact_df["order_purchase_timestamp"].dt.hour.astype(int)

# 3. Load: الاتصال بـ SQL Server ورفع Dim_Date و Dim_Customer و Dim_Seller و Dim_Product و Fact_Orders
server = r".\SQLEXPRESS"
database = "olist_dw"
driver = "ODBC Driver 18 for SQL Server"

params = urllib.parse.quote_plus(
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"Trusted_Connection=yes;"
    f"TrustServerCertificate=yes;"
)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)

all_dates = pd.concat([
    orders_clean["order_purchase_timestamp"].dt.normalize(),
    orders_clean["order_approved_at"].dt.normalize(),
    orders_clean["order_delivered_carrier_date"].dt.normalize(),
    orders_clean["order_delivered_customer_date"].dt.normalize(),
    orders_clean["order_estimated_delivery_date"].dt.normalize(),
]).dropna().drop_duplicates().sort_values()

dim_date = pd.DataFrame({"full_date": all_dates})
dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
dim_date["year"] = dim_date["full_date"].dt.year.astype(int)
dim_date["quarter"] = dim_date["full_date"].dt.quarter.astype(int)
dim_date["month"] = dim_date["full_date"].dt.month.astype(int)
dim_date["month_name"] = dim_date["full_date"].dt.month_name()
dim_date["day"] = dim_date["full_date"].dt.day.astype(int)
dim_date["day_of_week"] = (dim_date["full_date"].dt.day_of_week + 1).astype(int)
dim_date["day_name"] = dim_date["full_date"].dt.day_name()
dim_date["is_weekend"] = dim_date["full_date"].dt.day_of_week.isin([5, 6]).astype(int)

dim_date = dim_date[[
    "date_key", "full_date", "year", "quarter", "month",
    "month_name", "day", "day_of_week", "day_name", "is_weekend"
]]

dim_customer_df = customers_clean[[
    "customer_id", "customer_unique_id", "customer_city", "customer_state", "customer_region"
]].drop_duplicates(subset=["customer_id"]).copy()

dim_seller_df = sellers[[
    "seller_id", "seller_city", "seller_state"
]].drop_duplicates(subset=["seller_id"]).copy()

dim_product_df = products_clean[[
    "product_id", "product_category", "product_weight_g",
    "product_length_cm", "product_height_cm", "product_width_cm"
]].drop_duplicates(subset=["product_id"]).copy()

dim_date.to_sql("Dim_Date", con=engine, if_exists="append", index=False)
dim_customer_df.to_sql("Dim_Customer", con=engine, if_exists="append", index=False)
dim_seller_df.to_sql("Dim_Seller", con=engine, if_exists="append", index=False)
dim_product_df.to_sql("Dim_Product", con=engine, if_exists="append", index=False)

db_cust = pd.read_sql("SELECT customer_key, customer_id FROM Dim_Customer", con=engine)
db_sell = pd.read_sql("SELECT seller_key, seller_id FROM Dim_Seller", con=engine)
db_prod = pd.read_sql("SELECT product_key, product_id FROM Dim_Product", con=engine)

fact_ready = (
    fact_df.merge(db_cust, on="customer_id", how="left")
           .merge(db_sell, on="seller_id", how="left")
           .merge(db_prod, on="product_id", how="left")
)

fact_ready["date_key"] = fact_ready["order_purchase_timestamp"].dt.strftime("%Y%m%d").astype(int)

fact_to_load = fact_ready[[
    "date_key",
    "time_key",
    "customer_key",
    "seller_key",
    "product_key",
    "order_id",
    "order_item_id",
    "price",
    "freight_value",
    "delivery_days",
    "delay_days",
    "estimated_delivery_days",
    "seller_handover_days",
    "is_late",
    "review_score",
    "distance_km",
    "order_status",
]].copy()

for col in ["price", "freight_value", "distance_km", "review_score"]:
    fact_to_load[col] = pd.to_numeric(fact_to_load[col], errors="coerce").replace([np.inf, -np.inf], np.nan)

fact_to_load.to_sql("Fact_Orders", con=engine, if_exists="append", index=False, chunksize=5000)

print("Updated DW loaded successfully!")
print("Fact_Orders rows:", len(fact_to_load))