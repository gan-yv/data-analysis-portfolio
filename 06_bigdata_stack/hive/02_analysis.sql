-- HiveQL：离线分析查询示例
-- 运行：hive -f 06_bigdata_stack/hive/02_analysis.sql

USE ecommerce;

-- 1) 每日 GMV 与订单数
SELECT dt,
       ROUND(SUM(pay_amount), 2)     AS gmv,
       COUNT(DISTINCT order_id)      AS orders
FROM order_detail
WHERE dt BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY dt
ORDER BY dt;

-- 2) 指定日期各类目 GMV Top-3
SELECT category,
       ROUND(SUM(pay_amount), 2) AS gmv
FROM order_detail
WHERE dt = '2025-06-01'
GROUP BY category
ORDER BY gmv DESC
LIMIT 3;

-- 3) 注册 -> 首单转化（用户维度表 + 订单明细表关联）
SELECT u.region,
       COUNT(DISTINCT u.user_id) AS registered_users,
       COUNT(DISTINCT o.user_id) AS paid_users,
       ROUND(COUNT(DISTINCT o.user_id) / COUNT(DISTINCT u.user_id), 4) AS conversion
FROM user_info u
LEFT JOIN order_detail o ON u.user_id = o.user_id
GROUP BY u.region;
