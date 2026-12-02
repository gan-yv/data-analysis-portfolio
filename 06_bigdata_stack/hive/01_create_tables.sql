-- HiveQL：建库与建表（订单明细分区表）
-- 运行：hive -f 06_bigdata_stack/hive/01_create_tables.sql

CREATE DATABASE IF NOT EXISTS ecommerce;
USE ecommerce;

-- 订单明细：按日期 dt 分区，Parquet 列式存储，适合大规模离线分析
CREATE EXTERNAL TABLE IF NOT EXISTS order_detail (
    order_id    BIGINT,
    user_id     BIGINT,
    product_id  BIGINT,
    category    STRING,
    quantity    INT,
    unit_price  DECIMAL(10,2),
    pay_amount  DECIMAL(10,2)
)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '/warehouse/ecommerce/order_detail';

-- 用户维度表
CREATE EXTERNAL TABLE IF NOT EXISTS user_info (
    user_id       BIGINT,
    register_date STRING,
    region        STRING,
    age_group     STRING,
    gender        STRING
)
STORED AS PARQUET
LOCATION '/warehouse/ecommerce/user_info';
