-- 业务问题：注册 -> 首单 -> 复购 的整体转化漏斗
WITH user_stage AS (
    -- 统计每个用户的付费订单数
    SELECT u.user_id,
           COUNT(o.order_id) AS order_cnt
    FROM users u
    LEFT JOIN orders o
           ON u.user_id = o.user_id
          AND o.order_status = 'paid'
    GROUP BY u.user_id
),
funnel AS (
    SELECT 1 AS step, '注册用户' AS stage, COUNT(*) AS users FROM user_stage
    UNION ALL
    SELECT 2 AS step, '首单用户' AS stage, SUM(CASE WHEN order_cnt >= 1 THEN 1 ELSE 0 END) AS users FROM user_stage
    UNION ALL
    SELECT 3 AS step, '复购用户' AS stage, SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END) AS users FROM user_stage
)
SELECT f.stage,
       f.users,
       -- 相对注册总人数的转化率
       ROUND(100.0 * f.users / b.users, 1) AS conv_vs_register
FROM funnel f
JOIN funnel b ON b.step = 1
ORDER BY f.step;
