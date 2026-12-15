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
2. Open `01_olap_operations.sql` in SSMS and run each query block separately (F5).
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
* [Slice] [e.g. In 2017, monthly orders grew from 750 (January) to a peak of 7,288 (November), and revenue from 111,798 to 987,648.]
* <img width="743" height="254" alt="slice" src="https://github.com/user-attachments/assets/5c9cb8ef-49a5-4e90-a89e-b8eedea59cee" />
* [Dice] [e.g. The highest-revenue combination is health_beauty in SP in 2018 (298,148).]
*<img width="591" height="427" alt="dice" src="https://github.com/user-attachments/assets/c432702c-12c6-4dce-89bb-0b2f3e496193" />
* [Roll-Up] [e.g.  Late Rate was 5.65% in 2017 and 7.73% in 2018 (January to August), 6.79% overall. The worst month was March 2018 (18.96%).]
* <img width="661" height="464" alt="roll-up" src="https://github.com/user-attachments/assets/2facbc74-4303-43af-9559-2b34d0a224fd" />
* [Drill-Down] [e.g. The Northeast has the highest Late Rate (12.76%), and AL is the highest state (21.46%). Within SP (4.50%), Campinas reaches 8.50%.]
* Region
* <img width="316" height="131" alt="image" src="https://github.com/user-attachments/assets/a85cfbba-56a6-4c27-b24a-877d16d704ef" />
* State
* <img width="714" height="535" alt="image" src="https://github.com/user-attachments/assets/faaae216-637f-4d51-8d0b-6c5503e2afac" />
* SP
* <img width="730" height="869" alt="image" src="https://github.com/user-attachments/assets/31790504-7268-4fb0-9af2-bc86355adb8e" />
* [Pivot] [e.g. n 2017, November shows a rise in Late Rate across many states, for example RJ (25.99%). Small states fluctuate sharply because of low order counts.]
* Revenue
* <img width="853" height="537" alt="pivot revenue" src="https://github.com/user-attachments/assets/341fa7de-aeaa-42d5-90ae-b98e68afe882" />
* Late_rate
* <img width="1056" height="605" alt="image" src="https://github.com/user-attachments/assets/506ace09-9911-4a43-a8a6-e259a7448cb2" />
