-- 业务问题：各类目月度 GMV 与环比增长（CTE + LAG 窗口函数）
WITH monthly_gmv AS (
    SELECT p.category,
           strftime('%Y-%m', o.order_date) AS month,
           ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS gmv
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p     ON oi.product_id = p.product_id
    WHERE o.order_status = 'paid'
    GROUP BY p.category, month
)
SELECT category,
       month,
       gmv,
       -- LAG 取同一类目上一个月的 GMV，两者相减即环比增长额
       ROUND(gmv - LAG(gmv) OVER (PARTITION BY category ORDER BY month), 2) AS mom_change
FROM monthly_gmv
ORDER BY category, month;
