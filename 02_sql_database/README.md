# 02 · 数据库与 SQL 实战

对应 JD 能力：**数据库、SQL**。

## 目标

用一个电商交易数据库展示三件事：数据库设计（表结构、约束、索引）、数据导入、复杂业务 SQL。所有查询可在 SQLite 上一键复现。

## 数据来源

数据为「模拟数据（合成数据）」，由 `seed_data.py` 生成（固定随机种子 42，可复现）。电商交易明细属于公司私密数据、基本不公开，因此这里按真实电商业务常见的表结构合成一份高度仿真的数据，用于演示数据库设计与 SQL 能力。

## 表结构与关系

```mermaid
erDiagram
    users ||--o{ orders : "下单"
    orders ||--o{ order_items : "包含"
    products ||--o{ order_items : "被购买"
    users ||--o{ events : "产生"
```

| 表 | 说明 | 关键字段 |
| --- | --- | --- |
| users | 注册用户 | user_id, register_date, region, age_group, gender, channel |
| products | 商品 | product_id, category, sub_category, price |
| orders | 订单头 | order_id, user_id, order_date, order_status, pay_amount |
| order_items | 订单明细 | order_item_id, order_id, product_id, quantity, unit_price, discount |
| events | 行为日志 | event_id, user_id, event_type, event_time, device |

## 查询清单

| 文件 | 业务问题 | 用到的 SQL 能力 |
| --- | --- | --- |
| 01_retention.sql | 按注册日期 cohort 的 0/1/7/30 日留存 | CTE、LEFT JOIN、CASE、julianday |
| 02_funnel.sql | 注册 → 首单 → 复购漏斗 | CTE、UNION ALL、聚合 |
| 03_rfm.sql | RFM 用户分层 | NTILE 窗口函数、COALESCE |
| 04_topn.sql | 各类目 GMV Top-3 商品 | ROW_NUMBER 窗口函数、PARTITION BY |
| 05_window.sql | 每日 / 累计 / 7 日移动平均销售额 | 滚动窗口（ROWS BETWEEN） |
| 06_cte.sql | 各类目月度 GMV 与环比 | LAG 窗口函数、strftime |

## 运行方式

```powershell
python -X utf8 02_sql_database/seed_data.py      # 1. 生成数据并建库
python -X utf8 02_sql_database/run_queries.py    # 2. 执行全部 SQL 并打印结果
```

## 技术栈

SQLite（零配置、可复现）。查询中已标注 SQLite 特有函数（如 `julianday`、`strftime`），迁移到 MySQL / PostgreSQL / Hive 时替换对应日期函数即可。
