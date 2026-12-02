"""
看板数据准备脚本
================
从 02 项目的 SQLite 数据库（02_sql_database/data/ecommerce.db）中，
用 SQL 聚合出看板所需的各类 CSV 文件，输出到本目录 data/ 下。

这样做的目的：看板只依赖轻量 CSV，便于本地运行和部署到 Streamlit Cloud，
也便于把同一份数据导入 Power BI 复现。

运行：
    python -X utf8 04_bi_dashboard/prepare_dashboard_data.py
"""
from pathlib import Path
import sqlite3

import pandas as pd

# 目录约定：本脚本在 04_bi_dashboard/ 下，数据库在上一级的 02_sql_database/data/
BASE = Path(__file__).resolve().parent
DB = BASE.parent / "02_sql_database" / "data" / "ecommerce.db"
OUT = BASE / "data"
OUT.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB)

# ---------- 1. 每日销售汇总：GMV、订单数、下单用户数 ----------
daily = pd.read_sql_query(
    """
    SELECT order_date AS date,
           ROUND(SUM(pay_amount), 2) AS gmv,
           COUNT(order_id) AS orders,
           COUNT(DISTINCT user_id) AS buyers
    FROM orders
    WHERE order_status = 'paid'
    GROUP BY order_date
    ORDER BY order_date
    """,
    conn,
)
daily.to_csv(OUT / "daily_sales.csv", index=False)

# ---------- 2. 类目月度 GMV：用于类目趋势与占比分析 ----------
category_monthly = pd.read_sql_query(
    """
    SELECT strftime('%Y-%m', o.order_date) AS month,
           p.category,
           ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS gmv
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p     ON oi.product_id = p.product_id
    WHERE o.order_status = 'paid'
    GROUP BY month, p.category
    ORDER BY month, p.category
    """,
    conn,
)
category_monthly.to_csv(OUT / "category_monthly.csv", index=False)

# ---------- 3. 地区销售汇总：用于地区对比 ----------
region = pd.read_sql_query(
    """
    SELECT u.region,
           ROUND(SUM(o.pay_amount), 2) AS gmv,
           COUNT(o.order_id) AS orders
    FROM orders o
    JOIN users u ON o.user_id = u.user_id
    WHERE o.order_status = 'paid'
    GROUP BY u.region
    ORDER BY gmv DESC
    """,
    conn,
)
region.to_csv(OUT / "region_sales.csv", index=False)

# ---------- 4. 转化漏斗：注册 -> 首单 -> 复购 ----------
funnel = pd.read_sql_query(
    """
    WITH user_stage AS (
        SELECT u.user_id, COUNT(o.order_id) AS order_cnt
        FROM users u
        LEFT JOIN orders o ON u.user_id = o.user_id AND o.order_status = 'paid'
        GROUP BY u.user_id
    )
    SELECT '注册用户' AS stage, COUNT(*) AS users FROM user_stage
    UNION ALL SELECT '首单用户', SUM(CASE WHEN order_cnt >= 1 THEN 1 ELSE 0 END) FROM user_stage
    UNION ALL SELECT '复购用户', SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END) FROM user_stage
    """,
    conn,
)
funnel.to_csv(OUT / "funnel.csv", index=False)

# ---------- 5. KPI 汇总：总 GMV、订单数、用户数、转化率、客单价 ----------
kpi = pd.read_sql_query(
    """
    SELECT (SELECT COUNT(*) FROM users) AS users,
           COUNT(o.order_id) AS orders,
           ROUND(SUM(o.pay_amount), 2) AS gmv,
           COUNT(DISTINCT o.user_id) AS buyers
    FROM orders o
    WHERE o.order_status = 'paid'
    """,
    conn,
)
kpi["conversion"] = (kpi["buyers"] / kpi["users"]).round(4)   # 注册 -> 首单 转化率
kpi["aov"] = (kpi["gmv"] / kpi["orders"]).round(2)            # 客单价 = GMV / 订单数
kpi.to_csv(OUT / "kpi.csv", index=False)

conn.close()

print("看板数据已生成 ->", OUT)
for f in sorted(OUT.glob("*.csv")):
    print(f"  {f.name}")
