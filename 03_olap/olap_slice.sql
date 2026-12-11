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
