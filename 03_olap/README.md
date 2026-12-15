## OLAP Operations (Stage 3)

### Architecture: ROLAP
We use **ROLAP**. The warehouse already lives in SQL Server as a star schema, so each OLAP
operation is written directly as SQL against `Fact_Orders` and its dimensions. No separate cube
has to be built or refreshed, results always reflect the loaded data, and with about 110K fact
rows the relational engine aggregates quickly. MOLAP would add a cube-processing step with no
real benefit at this size.

### Operations and where they come from in the schema
| Operation | What it does | Tables / hierarchy used |
|---|---|---|
| Slice | Fixes one dimension value: year = 2017 | `Fact_Orders` + `Dim_Date` |
| Dice | Filters state, category and year together | `Dim_Date`, `Dim_Customer`, `Dim_Product` |
| Roll-Up | Delay and late rate from month to year to total | `Dim_Date` (month → year), `GROUP BY ROLLUP` |
| Drill-Down | Region → state → city late rate | `Dim_Customer` (region → state → city) |
| Pivot | States in rows, months in columns (revenue and late rate) | `Dim_Customer`, `Dim_Date`, `PIVOT` |

### How to run
1. Restore `olist_dw.bak` (or build the warehouse with `01_create_dw.sql` + `etl_olist.py`).
2. Open `02_olap_operations.sql` in SSMS and run each query block separately (F5).
3. Optional: `python olap_olist.py` runs the same operations and saves the results as CSV files
   in `olap_output/`. Edit the `SERVER` variable in the script if your instance name differs.

### Notes
* Delay metrics, late rate and order counts are computed on a **one-row-per-order** CTE
  (`orders_dedup`) to avoid double-counting items, as described in the grain notes above.
  `SUM(price)` is used directly because price is stored at item level.
* The grand-total row of the Roll-Up gives the official Late Rate of **6.79%**, which matches
  the validation table.
* Data ends in **August 2018**, so 2018 has 8 months. Compare Jan-Aug across years, or compare
  rates rather than totals.
* In the Dice, an order with items from several categories counts once under each category,
  so category order counts do not add up to total orders.
* In the Pivot, small states have few orders per month, so one late order can move a cell a lot.

### Key findings
* [Slice] [e.g. 2017 revenue grew from X in January to Y in November.]
* <img width="743" height="254" alt="slice" src="https://github.com/user-attachments/assets/5c9cb8ef-49a5-4e90-a89e-b8eedea59cee" />
* [Roll-Up] [e.g. average delay and late rate by year, and the worst month.]
* <img width="661" height="464" alt="roll-up" src="https://github.com/user-attachments/assets/2facbc74-4303-43af-9559-2b34d0a224fd" />
* [Drill-Down] [e.g. region X has the highest late rate, driven by state Y and cities Z.]
* <img width="560" height="540" alt="drill down " src="https://github.com/user-attachments/assets/ea42ce90-f20f-442e-a6d6-e8788d555105" />
<img width="988" height="640" alt="drill down state" src="https://github.com/user-attachments/assets/f4d90908-8e08-410b-9c7d-ac7bd13393de" />
* [Pivot] [e.g. late rate peaks in month M across most states.]olap
* <img width="853" height="537" alt="pivot revenue" src="https://github.com/user-attachments/assets/341fa7de-aeaa-42d5-90ae-b98e68afe882" />
<img width="990" height="541" alt="pivot late_rate" src="https://github.com/user-attachments/assets/9a6a4e9e-e8b5-41e6-b672-cedfd876d927" />
