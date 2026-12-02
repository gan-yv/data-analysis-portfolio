-- ============================================================
-- 电商数据库表结构（SQLite 方言）
-- 执行前先开启外键约束：PRAGMA foreign_keys = ON;
-- 表关系：users(1) ──< orders(N) ──< order_items(N) >── products(1)
--         users(1) ──< events(N)
-- ============================================================

-- 用户表：注册用户的基本属性
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY,   -- 用户唯一标识
    register_date TEXT NOT NULL,         -- 注册日期，格式 YYYY-MM-DD
    region        TEXT NOT NULL,         -- 地区
    age_group     TEXT NOT NULL,         -- 年龄段
    gender        TEXT NOT NULL,         -- 性别
    channel       TEXT NOT NULL          -- 注册渠道（organic / ads / referral）
);

-- 商品表：商品维度信息
CREATE TABLE IF NOT EXISTS products (
    product_id   INTEGER PRIMARY KEY,    -- 商品唯一标识
    category     TEXT NOT NULL,          -- 一级类目
    sub_category TEXT NOT NULL,          -- 二级类目
    price        REAL NOT NULL           -- 售价
);

-- 订单表：用户下单的订单头信息
CREATE TABLE IF NOT EXISTS orders (
    order_id     INTEGER PRIMARY KEY,    -- 订单唯一标识
    user_id      INTEGER NOT NULL,       -- 下单用户
    order_date   TEXT NOT NULL,          -- 下单日期，格式 YYYY-MM-DD
    order_status TEXT NOT NULL,          -- 订单状态：paid / cancelled / refunded
    total_amount REAL NOT NULL,          -- 订单总金额
    pay_amount   REAL NOT NULL,          -- 实付金额（取消/退款订单为 0）
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 订单明细表：一个订单包含 1~N 个商品行
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INTEGER PRIMARY KEY,   -- 明细唯一标识
    order_id      INTEGER NOT NULL,      -- 所属订单
    product_id    INTEGER NOT NULL,      -- 商品
    quantity      INTEGER NOT NULL,      -- 购买数量
    unit_price    REAL NOT NULL,         -- 成交单价
    discount      REAL DEFAULT 0,        -- 折扣率（0~1，0 表示无折扣）
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 用户行为日志表：浏览 / 加购 / 下单等埋点事件
CREATE TABLE IF NOT EXISTS events (
    event_id   INTEGER PRIMARY KEY,      -- 事件唯一标识
    user_id    INTEGER NOT NULL,         -- 触发事件的用户
    event_type TEXT NOT NULL,            -- 事件类型：view / cart / order
    event_time TEXT NOT NULL,            -- 事件发生时间，格式 YYYY-MM-DD HH:MM:SS
    device     TEXT NOT NULL,            -- 设备：mobile / desktop
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 常用查询索引：加速按用户、按日期、按商品的关联与筛选
CREATE INDEX IF NOT EXISTS idx_orders_user    ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_date    ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_items_order    ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_items_product  ON order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_events_user_time ON events(user_id, event_time);
