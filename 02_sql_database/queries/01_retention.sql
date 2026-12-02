-- 业务问题：按注册日期划分用户 cohort，计算注册后当日 / 次日 / 7日 / 30日的有下单留存率
WITH user_orders AS (
    -- 把用户与其付费订单关联；LEFT JOIN 保留未下过单的用户，用于做留存分母
    SELECT u.user_id,
           u.register_date,
           o.order_date
    FROM users u
    LEFT JOIN orders o
           ON u.user_id = o.user_id
          AND o.order_status = 'paid'
)
SELECT register_date AS cohort,
       COUNT(DISTINCT user_id) AS cohort_size,
       -- 注册当天(0天)内下单的占比
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN julianday(order_date) - julianday(register_date) = 0 THEN user_id END)
             / COUNT(DISTINCT user_id), 1) AS d0_retention,
       -- 注册次日(1天)内下单的占比
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN julianday(order_date) - julianday(register_date) = 1 THEN user_id END)
             / COUNT(DISTINCT user_id), 1) AS d1_retention,
       -- 注册后 7 日内下单的占比
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN julianday(order_date) - julianday(register_date) BETWEEN 0 AND 6 THEN user_id END)
             / COUNT(DISTINCT user_id), 1) AS d7_retention,
       -- 注册后 30 日内下单的占比
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN julianday(order_date) - julianday(register_date) BETWEEN 0 AND 29 THEN user_id END)
             / COUNT(DISTINCT user_id), 1) AS d30_retention
FROM user_orders
GROUP BY register_date
ORDER BY register_date;
