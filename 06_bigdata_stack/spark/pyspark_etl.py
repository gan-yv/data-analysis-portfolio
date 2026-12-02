"""
PySpark 离线批处理示例：电商订单日志 -> 每日 / 类目 GMV 指标
=============================================================
演示 Spark 的两套编程方式：
  1. Spark SQL：注册临时视图后写 SQL 计算每日 GMV
  2. DataFrame API：分组聚合 + 窗口函数计算类目排名

运行（本地模式，需要 Java 8/11 与 pyspark）：
    python -X utf8 06_bigdata_stack/spark/pyspark_etl.py

真实生产环境一般从 HDFS / Hive / Kafka 读取数据，这里为了可复现，
先生成 1000 行模拟订单数据（固定随机种子）。
"""
import random
from datetime import date, timedelta
from pathlib import Path

from pyspark.sql import SparkSession, Window, functions as F
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"

# 创建本地模式 SparkSession（单机即可跑，生产环境换成 yarn/k8s 等集群模式）
spark = (
    SparkSession.builder
    .appName("EcommerceETL")
    .master("local[*]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")  # 减少日志噪音

# ---------- 1. 生成模拟订单数据（真实场景改为读取 HDFS/Hive/Kafka） ----------
rng = random.Random(42)
cats = ["electronics", "clothing", "food", "home", "beauty"]
regions = ["east", "south", "north", "southwest", "other"]
start = date(2025, 1, 1)
rows = []
for i in range(1000):
    d = start + timedelta(days=i % 365)
    rows.append(
        (
            i + 1,
            d,
            rng.choice(cats),
            rng.choice(regions),
            rng.randint(1, 3),
            round(rng.uniform(10, 2000), 2),
        )
    )

schema = StructType(
    [
        StructField("order_id", IntegerType(), False),
        StructField("order_date", DateType(), False),
        StructField("category", StringType(), False),
        StructField("region", StringType(), False),
        StructField("quantity", IntegerType(), False),
        StructField("amount", DoubleType(), False),
    ]
)
df = spark.createDataFrame(rows, schema)

# ---------- 2. Spark SQL：注册临时视图，计算每日 GMV 与订单数 ----------
df.createOrReplaceTempView("orders")

daily = spark.sql(
    """
    SELECT order_date,
           ROUND(SUM(amount * quantity), 2) AS gmv,
           COUNT(*) AS order_cnt
    FROM orders
    GROUP BY order_date
    ORDER BY order_date
    """
)

# ---------- 3. DataFrame API：各类目 GMV 排名（窗口函数） ----------
category = (
    df.groupBy("category")
    .agg(F.round(F.sum(F.col("amount") * F.col("quantity")), 2).alias("gmv"))
    .withColumn("rank", F.row_number().over(Window.orderBy(F.col("gmv").desc())))
    .orderBy("rank")
)

print("=== 每日 GMV（前 5 行）===")
daily.show(5, truncate=False)

print("=== 各类目 GMV 排名 ===")
category.show(truncate=False)

# ---------- 4. 写出结果（本地模式直接写文件，集群模式可写 Hive/对象存储） ----------
OUT.mkdir(parents=True, exist_ok=True)
daily.coalesce(1).write.mode("overwrite").option("header", True).csv(str(OUT / "daily_gmv"))
category.coalesce(1).write.mode("overwrite").option("header", True).csv(str(OUT / "category_gmv"))
print("结果已写出 ->", OUT)

spark.stop()
