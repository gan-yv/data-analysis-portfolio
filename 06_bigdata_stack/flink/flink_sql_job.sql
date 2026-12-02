-- Flink SQL：实时统计每 5 分钟窗口内各类目的下单金额
-- 运行环境：Flink SQL Client；source 为 Kafka，结果写回 Kafka。

-- 事件源表：从 Kafka 读取用户行为 JSON
CREATE TABLE user_events (
    user_id     BIGINT,
    event_type  STRING,
    product_id  BIGINT,
    category    STRING,
    amount      DECIMAL(10,2),
    ts          TIMESTAMP(3),
    -- 事件时间水位线：允许 5 秒乱序
    WATERMARK FOR ts AS ts - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'user_events',
    'properties.bootstrap.servers' = 'localhost:9092',
    'format' = 'json',
    'scan.startup.mode' = 'latest-offset'
);

-- 结果表：写入类目 GMV 聚合结果到 Kafka
CREATE TABLE category_gmv_sink (
    window_start TIMESTAMP(3),
    category     STRING,
    gmv          DECIMAL(10,2),
    PRIMARY KEY (window_start, category) NOT ENFORCED
) WITH (
    'connector' = 'kafka',
    'topic' = 'category_gmv',
    'properties.bootstrap.servers' = 'localhost:9092',
    'format' = 'json'
);

-- 滚动窗口聚合：每 5 分钟统计一次各类目下单金额
INSERT INTO category_gmv_sink
SELECT TUMBLE_START(ts, INTERVAL '5' MINUTE) AS window_start,
       category,
       SUM(amount) AS gmv
FROM user_events
WHERE event_type = 'order'
GROUP BY TUMBLE(ts, INTERVAL '5' MINUTE), category;
