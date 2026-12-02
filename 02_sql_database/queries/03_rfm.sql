-- 业务问题：RFM 用户分层
--   Recency（最近一次购买距今）、Frequency（购买次数）、Monetary（累计消费金额）
--   以 2026-01-01 作为分析基准日
WITH rfm AS (
    SELECT u.user_id,
           -- 从未购买的用户 recency 记为 365 天（视为很久未活跃）
           COALESCE(CAST(julianday('2026-01-01') - julianday(MAX(o.order_date)) AS INTEGER), 365) AS recency_days,
           COUNT(o.order_id) AS frequency,
           ROUND(COALESCE(SUM(o.pay_amount), 0), 2) AS monetary
    FROM users u
    LEFT JOIN orders o
           ON u.user_id = o.user_id
          AND o.order_status = 'paid'
    GROUP BY u.user_id
)
SELECT user_id,
       recency_days,
       frequency,
       monetary,
       -- NTILE(4) 把用户均分成 4 档；R 越小越好(1 最好)，F / M 越大越好(4 最好)
       NTILE(4) OVER (ORDER BY recency_days ASC) AS r_score,
       NTILE(4) OVER (ORDER BY frequency DESC)   AS f_score,
       NTILE(4) OVER (ORDER BY monetary DESC)    AS m_score
FROM rfm
ORDER BY user_id
LIMIT 20;
