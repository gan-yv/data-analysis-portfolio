-- 业务问题：每个一级类目的 GMV Top-3 商品
WITH product_gmv AS (
    SELECT p.category,
           p.product_id,
           ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS gmv
    FROM order_items oi
    JOIN orders o   ON oi.order_id = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    WHERE o.order_status = 'paid'
    GROUP BY p.category, p.product_id
),
ranked AS (
    SELECT category,
           product_id,
           gmv,
           -- 按类目分区、按 GMV 降序排名
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY gmv DESC) AS rn
    FROM product_gmv
)
SELECT category, product_id, gmv, rn
FROM ranked
WHERE rn <= 3
ORDER BY category, rn;
