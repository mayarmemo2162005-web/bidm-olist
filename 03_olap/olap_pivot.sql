USE olist_dw;

-- PIVOT: states in rows and months in columns 2017 (late rate)
WITH orders_dedup AS (
    SELECT order_id, date_key, customer_key,
           MAX(CAST(is_late AS INT)) AS is_late
    FROM Fact_Orders
    GROUP BY order_id, date_key, customer_key
),
rates AS (
    SELECT c.customer_state, d.month,
           ROUND(100.0 * SUM(o.is_late) / COUNT(*), 2) AS late_rate_pct
    FROM orders_dedup o
    JOIN Dim_Date     d ON o.date_key     = d.date_key
    JOIN Dim_Customer c ON o.customer_key = c.customer_key
    WHERE d.year = 2017
    GROUP BY c.customer_state, d.month
)
SELECT customer_state,
       [1] AS Jan, [2] AS Feb, [3] AS Mar, [4] AS Apr,
       [5] AS May, [6] AS Jun, [7] AS Jul, [8] AS Aug,
       [9] AS Sep, [10] AS Oct, [11] AS Nov, [12] AS Dec
FROM rates
PIVOT (
    MAX(late_rate_pct) FOR month IN ([1],[2],[3],[4],[5],[6],[7],[8],[9],[10],[11],[12])
) pvt
ORDER BY customer_state;

-- PIVOT STATES IN ROW,MONTHS IN COLUMNS 2017 (Revenue)
SELECT customer_state,
       [1] AS Jan, [2] AS Feb, [3] AS Mar, [4] AS Apr,
       [5] AS May, [6] AS Jun, [7] AS Jul, [8] AS Aug,
       [9] AS Sep, [10] AS Oct, [11] AS Nov, [12] AS Dec
FROM (
    SELECT c.customer_state, d.month, f.price
    FROM Fact_Orders f
    JOIN Dim_Date     d ON f.date_key     = d.date_key
    JOIN Dim_Customer c ON f.customer_key = c.customer_key
    WHERE d.year = 2017
) src
PIVOT (
    SUM(price) FOR month IN ([1],[2],[3],[4],[5],[6],[7],[8],[9],[10],[11],[12])
) pvt
ORDER BY customer_state;

