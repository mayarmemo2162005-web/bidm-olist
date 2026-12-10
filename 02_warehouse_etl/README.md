# Data Warehouse & ETL

## Star Schema Grain & Key Notes

### 1. Fact Table Grain
* The grain of `Fact_Orders` is at the **order item level**: each row is one `order_id` + `order_item_id` pair, identified by the surrogate key `order_key`. It covers **delivered orders only** within the analysis window (**January 2017 to August 2018**).
* Because order-level attributes (such as `review_score`, `delivery_days`, `delay_days`, and `is_late`) and order-level identifiers (`order_id`) repeat across multiple items in the same order (including orders with multiple sellers), **aggregations must avoid double-counting**:
  * Use `COUNT(DISTINCT order_id)` when counting orders or calculating order-level metrics such as **AOV** and **Late Rate** (per project definitions).
  * Aggregate or deduplicate at the `order_id` level when computing order-level averages or order-level KPIs, rather than taking a naive row-level average across items.
  * `SUM(price)` (**Revenue**) is safe from double-counting because `price` is stored at the item level.

### 2. ETL & Data Handling Notes
* **Scope & Filtering:** Keep delivered orders with valid delivery dates in the Jan 2017 - Aug 2018 window; exclude canceled/unfinished orders. As a result, `order_status` is always `delivered` in the fact table.
* **Time & Date Dimensions:** `date_key` links to `Dim_Date` (purchase date hierarchy) and `time_key` links to `Dim_Time` (purchase hour/period).
* **Reviews:** Orders with more than one review are collapsed to a single `review_score` per order (the average of its reviews).
* **Geography & Distance:** Map states to regions (`North`, `Northeast`, `Central-West`, `Southeast`, `South`) as defined in Stage 1. Keep missing `distance_km` values as `NULL` (do not replace with `0`) and exclude `NULL`s from distance-based calculations.
* **Product Categories:** Standardize category names in English using the translation lookup and handle uncategorized items consistently (e.g., `unknown`).
* **Seller Handover:** `seller_handover_days` = carrier delivery date minus purchase date. Negative values (data errors) are set to `NULL`.

### 3. How to Run
1. Download the Olist dataset from Kaggle and put the CSV files in the same folder as `etl_olist.py`.
2. Open SSMS and run `01_create_dw.sql` (creates the empty tables and fills `Dim_Time`).
3. Edit the `server` variable in `etl_olist.py` if your SQL Server name is different from `.\SQLEXPRESS`.
4. Run `python etl_olist.py` (loads the data).

**Always run the SQL script first, then the Python script.**

Requirements: SQL Server (Express) + SSMS, Python 3 with `pandas`, `numpy`, `sqlalchemy`, `pyodbc`, and ODBC Driver 18 for SQL Server.

### 4. Validation Results
| Check | Result |
|---|---|
| Clean orders (delivered, Jan 2017 - Aug 2018) | 96,203 |
| `Fact_Orders` rows | 109,872 |
| Late Rate (order level) | 6.79% |
| Rows with missing dimension keys | 0 |
| Rows with `distance_km` = NULL | 536 |

The reference Late Rate for the whole project is **6.79%**, calculated at the order level. A row-level average gives 6.61%, which is not the official figure.


### Restoring the Database (`olist_dw.bak`)

Team members can restore the pre-built `olist_dw` database directly in **SQL Server Management Studio (SSMS)** from the `olist_dw.bak` backup file rather than opening it as a regular file.

1. **Download `olist_dw.bak` from the Repository**
   - Open the project repository on GitHub and download `olist_dw.bak` (along with the project files) into a clear local folder on your machine.
   - *Verification:* Confirm that `olist_dw.bak` is saved locally on your device.

2. **Open SSMS and Connect to SQL Server**
   - Launch **SQL Server Management Studio (SSMS)** and connect to your local SQL Server instance.
   - *Verification:* The **Databases** node appears in **Object Explorer** on the left pane.

3. **Restore the Database Backup**
   - Right-click **Databases** and select **Restore Database...**.
   - Select **Device**, click the browse button (`...`), click **Add**, select the downloaded `olist_dw.bak` file, and click **OK** twice to confirm.
   - *Verification:* A restore success message appears, and the `olist_dw` database along with its tables is listed under **Databases**.
