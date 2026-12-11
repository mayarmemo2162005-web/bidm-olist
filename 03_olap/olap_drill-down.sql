USE olist_dw;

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
