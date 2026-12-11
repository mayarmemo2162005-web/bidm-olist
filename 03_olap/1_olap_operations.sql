USE olist_dw;

-- 1.SLICE 2017
SELECT d.month, d.month_name,
       COUNT(DISTINCT f.order_id) AS orders,
       SUM(f.price)               AS revenue
FROM Fact_Orders f
JOIN Dim_Date d ON f.date_key = d.date_key
WHERE d.year = 2017
GROUP BY d.month, d.month_name
ORDER BY d.month;

-- 2.Dice: STATE, CATEGORY AND YEAR

SELECT d.year, c.customer_state, p.product_category,
       COUNT(DISTINCT f.order_id) AS orders,
       SUM(f.price)               AS revenue
FROM Fact_Orders f
JOIN Dim_Date     d ON f.date_key     = d.date_key
JOIN Dim_Customer c ON f.customer_key = c.customer_key
JOIN Dim_Product  p ON f.product_key  = p.product_key
WHERE d.year IN (2017, 2018)
  AND c.customer_state IN ('SP', 'RJ', 'MG')
  AND p.product_category IN ('health_beauty', 'bed_bath_table', 'sports_leisure')
GROUP BY d.year, c.customer_state, p.product_category
ORDER BY d.year, c.customer_state, revenue DESC;

-- 3.ROLL-UP: DELAY FROM MONTH TO YEAR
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

-- 4.DRILL-DOWN FROM REGION TO CITY
-- Level 1: region
WITH orders_dedup AS (
    SELECT order_id, customer_key, MAX(CAST(is_late AS INT)) AS is_late
    FROM Fact_Orders
    GROUP BY order_id, customer_key
)
SELECT c.customer_region,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.is_late) / COUNT(*), 2) AS late_rate_pct
FROM orders_dedup o
JOIN Dim_Customer c ON o.customer_key = c.customer_key
GROUP BY c.customer_region
ORDER BY late_rate_pct DESC;
-- Level 2: state
WITH orders_dedup AS (
    SELECT order_id, customer_key,
           MAX(delay_days)           AS delay_days,
           MAX(CAST(is_late AS INT)) AS is_late
    FROM Fact_Orders
    GROUP BY order_id, customer_key
)
SELECT c.customer_state,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.is_late) / COUNT(*), 2) AS late_rate_pct
FROM orders_dedup o
JOIN Dim_Customer c ON o.customer_key = c.customer_key
GROUP BY c.customer_state
ORDER BY orders DESC;

-- Level 3: drill into SP
WITH orders_dedup AS (
    SELECT order_id, customer_key,
           MAX(delay_days)           AS delay_days,
           MAX(CAST(is_late AS INT)) AS is_late
    FROM Fact_Orders
    GROUP BY order_id, customer_key
)
SELECT c.customer_state, c.customer_city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.is_late) / COUNT(*), 2) AS late_rate_pct
FROM orders_dedup o
JOIN Dim_Customer c ON o.customer_key = c.customer_key
WHERE c.customer_state = 'SP'
GROUP BY c.customer_state, c.customer_city
ORDER BY orders DESC;

-- 5.PIVOT: states in rows and months in columns 2017 (late rate)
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

