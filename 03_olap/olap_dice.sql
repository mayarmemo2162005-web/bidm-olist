USE olist_dw;

--Dice: STATE, CATEGORY AND YEAR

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
