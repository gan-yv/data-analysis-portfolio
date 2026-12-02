# 06 · 大数据生态实战

对应 JD 能力：**熟悉 Hadoop、Hive、Spark、Flink、Kafka、Redis 等大数据生态组件**。

## 端到端数据流

```mermaid
flowchart LR
    A[用户行为事件] --> B[Kafka 消息队列]
    B --> C[Flink 实时流计算]
    B --> D[Spark 离线批处理]
    C --> E[Redis 热数据缓存]
    D --> F[Hive 数据仓库]
    F --> G[BI / 分析]
```

## 组件职责与代码

| 组件 | 作用 | 代码 |
| --- | --- | --- |
| Spark(PySpark) | 离线批处理：订单日志 -> 每日/类目 GMV | `spark/pyspark_etl.py`（本地模式可运行） |
| Hive | 离线数据仓库：建表与多维分析 SQL | `hive/01_create_tables.sql`、`hive/02_analysis.sql` |
| Kafka | 消息队列：行为事件生产与消费 | `kafka/producer.py`、`kafka/consumer.py` |
| Flink | 实时流计算：5 分钟窗口类目 GMV | `flink/flink_sql_job.sql` |
| Redis | 热数据缓存：结果缓存与过期 | `redis/redis_cache.py` |

## 运行说明

- PySpark 离线批处理可在本机直接运行（需 Java 8/11 + pyspark）：
  ```powershell
  python -X utf8 06_bigdata_stack/spark/pyspark_etl.py
  ```
- Kafka / Flink / Redis / Hive 需要集群环境；本机未装 Docker，完整集群请在有 Docker 的机器上按 `docker-compose.yml` 启动。各脚本/文件头部已注明依赖与前置条件。

## 技术栈

Hadoop / Hive / Spark(PySpark) / Flink / Kafka / Redis。
