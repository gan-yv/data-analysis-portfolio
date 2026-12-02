"""
生成模拟电商数据并导入 SQLite 数据库。

【数据来源说明】
数据为「模拟数据（合成数据）」，不是真实公司数据：电商交易明细属于公司私密数据，
基本不会公开。这里按照真实电商业务常见的表结构（用户 / 商品 / 订单 / 订单明细 /
行为日志），用固定随机种子合成一份高度仿真的数据，用来演示数据库设计与 SQL 能力。
随机种子固定为 42，任何人重跑都能得到完全相同的数据，保证可复现。

运行：
    python -X utf8 02_sql_database/seed_data.py
"""
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

BASE = Path(__file__).resolve().parent
DB = BASE / "data" / "ecommerce.db"
SCHEMA = BASE / "schema.sql"

# 各表规模
N_USERS = 5_000      # 用户数
N_PRODUCTS = 200     # 商品数
N_ORDERS = 20_000    # 订单数
N_EVENTS = 80_000    # 行为事件数

# 日期范围：2025 全年
dates_2025 = pd.date_range("2025-01-01", "2025-12-31", freq="D").strftime("%Y-%m-%d")

# ---------- 1. 用户表 ----------
users = pd.DataFrame({
    "user_id": np.arange(1, N_USERS + 1),
    "register_date": rng.choice(dates_2025, N_USERS),
    "region": rng.choice(
        ["east", "south", "north", "southwest", "other"],
        N_USERS,
        p=[0.30, 0.25, 0.20, 0.15, 0.10],
    ),
    "age_group": rng.choice(["18-24", "25-34", "35-44", "45+"], N_USERS, p=[0.30, 0.40, 0.20, 0.10]),
    "gender": rng.choice(["male", "female", "other"], N_USERS, p=[0.49, 0.49, 0.02]),
    "channel": rng.choice(["organic", "ads", "referral"], N_USERS, p=[0.50, 0.30, 0.20]),
})

# ---------- 2. 商品表 ----------
categories = ["electronics", "clothing", "food", "home", "beauty"]
cat_p = [0.25, 0.25, 0.20, 0.15, 0.15]
cat = rng.choice(categories, N_PRODUCTS, p=cat_p)
products = pd.DataFrame({
    "product_id": np.arange(1, N_PRODUCTS + 1),
    "category": cat,
    # 二级类目：用「类目 + 序号」简化，实际业务会是具体细分类目
    "sub_category": [f"{c}_{i % 10}" for i, c in enumerate(cat)],
    "price": np.round(rng.lognormal(mean=4.0, sigma=0.8, size=N_PRODUCTS), 2),
})

# ---------- 3. 订单表（先建订单头，金额稍后由明细汇总得到） ----------
# 部分用户会下多单：随机抽样时允许同一个 user_id 出现多次
orders = pd.DataFrame({
    "order_id": np.arange(1, N_ORDERS + 1),
    "user_id": rng.integers(1, N_USERS + 1, N_ORDERS),
    "order_date": rng.choice(dates_2025, N_ORDERS),
    # 大多数订单是正常支付，少量取消/退款，更接近真实业务
    "order_status": rng.choice(
        ["paid", "cancelled", "refunded"],
        N_ORDERS,
        p=[0.88, 0.07, 0.05],
    ),
})

# ---------- 4. 订单明细表（1 个订单 1~4 个商品行） ----------
n_items = rng.integers(1, 5, N_ORDERS)                       # 每个订单的商品行数
item_order_ids = np.repeat(orders["order_id"].values, n_items)  # 展开为明细行
items = pd.DataFrame({
    "order_item_id": np.arange(1, len(item_order_ids) + 1),
    "order_id": item_order_ids,
    "product_id": rng.integers(1, N_PRODUCTS + 1, len(item_order_ids)),
    "quantity": rng.integers(1, 4, len(item_order_ids)),
})
# 关联商品价格作为成交单价，并生成折扣
items = items.merge(products[["product_id", "price"]], on="product_id", how="left")
items["unit_price"] = items["price"].round(2)
items["discount"] = rng.choice([0.0, 0.1, 0.2], len(items), p=[0.70, 0.20, 0.10])
items = items.drop(columns=["price"])

# 用明细汇总出订单总金额：Σ(数量 × 单价 × (1 - 折扣))
items["line_amount"] = items["quantity"] * items["unit_price"] * (1 - items["discount"])
order_amount = items.groupby("order_id")["line_amount"].sum().reset_index(name="total_amount")
orders = orders.merge(order_amount, on="order_id", how="left")
orders["total_amount"] = orders["total_amount"].fillna(0).round(2)
# 实付金额：只有 paid 订单等于总金额，取消/退款为 0
orders["pay_amount"] = np.where(orders["order_status"] == "paid", orders["total_amount"], 0.0).round(2)

# ---------- 5. 行为日志表 ----------
event_day = rng.choice(dates_2025, N_EVENTS)                       # 随机日期
event_sec = pd.to_datetime(rng.uniform(0, 86400, N_EVENTS), unit="s").strftime("%H:%M:%S")  # 随机时间
events = pd.DataFrame({
    "event_id": np.arange(1, N_EVENTS + 1),
    "user_id": rng.integers(1, N_USERS + 1, N_EVENTS),
    # 行为占比：浏览最多，加购次之，下单最少，符合真实漏斗
    "event_type": rng.choice(["view", "cart", "order"], N_EVENTS, p=[0.80, 0.15, 0.05]),
    "event_time": event_day + " " + event_sec,
    "device": rng.choice(["mobile", "desktop"], N_EVENTS, p=[0.70, 0.30]),
})

# ---------- 6. 写入 SQLite ----------
DB.parent.mkdir(parents=True, exist_ok=True)
conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")
# 先建表（schema.sql），再按依赖顺序插入数据
conn.executescript(SCHEMA.read_text(encoding="utf-8"))
users.to_sql("users", conn, if_exists="append", index=False)
products.to_sql("products", conn, if_exists="append", index=False)
orders.to_sql("orders", conn, if_exists="append", index=False)
items[["order_item_id", "order_id", "product_id", "quantity", "unit_price", "discount"]].to_sql(
    "order_items", conn, if_exists="append", index=False
)
events.to_sql("events", conn, if_exists="append", index=False)
conn.commit()

# 打印校验信息
for table in ["users", "products", "orders", "order_items", "events"]:
    n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {n:,} 行")
conn.close()
print(f"数据库已生成 -> {DB}")
