USE olist_dw;

-- ROLL-UP: DELAY FROM MONTH TO YEAR
WITH orders_dedup AS (
    SELECT f.order_id, f.date_key,
           MAX(f.delay_days)           AS delay_days,
           MAX(CAST(f.is_late AS INT)) AS is_late
    FROM Fact_Orders f
    GROUP BY f.order_id, f.date_key
)
SELECT CASE WHEN GROUPING(d.year)  = 1 THEN 'All years'  ELSE CAST(d.year  AS VARCHAR(4)) END AS [year],
       CASE WHEN GROUPING(d.month) = 1 THEN 'All months' ELSE CAST(d.month AS VARCHAR(2)) END AS [month],
       COUNT(*)                                    AS orders,
       ROUND(AVG(CAST(o.delay_days AS FLOAT)), 2)  AS avg_delay_days,
       ROUND(100.0 * SUM(o.is_late) / COUNT(*), 2) AS late_rate_pct
FROM orders_dedup o
JOIN Dim_Date d ON o.date_key = d.date_key
GROUP BY ROLLUP (d.year, d.month)
ORDER BY GROUPING(d.year), d.year, GROUPING(d.month), d.month;