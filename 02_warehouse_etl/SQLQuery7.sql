SELECT COUNT(*) AS fact_rows, COUNT(DISTINCT order_id) AS orders FROM Fact_Orders;
-- المتوقع: 109,872 و 96,203
SELECT CAST(100.0 * SUM(CAST(is_late AS INT)) / COUNT(*) AS DECIMAL(5,2)) AS late_rate_items,
       (SELECT CAST(100.0 * SUM(CAST(is_late AS INT)) / COUNT(*) AS DECIMAL(5,2))
        FROM (SELECT order_id, MAX(CAST(is_late AS INT)) AS is_late
              FROM Fact_Orders GROUP BY order_id) t) AS late_rate_orders
FROM Fact_Orders;

SELECT COUNT(*) AS null_distance FROM Fact_Orders WHERE distance_km IS NULL;
SELECT COUNT(*) AS bad_keys FROM Fact_Orders WHERE customer_key IS NULL OR seller_key IS NULL OR product_key IS NULL;
-- bad_keys لازم يطلع 0