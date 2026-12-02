"""
Kafka 消费者示例：消费 user_events topic 并做实时计数。

依赖：pip install kafka-python
前置：Kafka broker 已启动，topic 中已有数据。
运行：python 06_bigdata_stack/kafka/consumer.py
"""
import json
from collections import Counter

from kafka import KafkaConsumer

BOOTSTRAP = "localhost:9092"
TOPIC = "user_events"

consumer = KafkaConsumer(
    TOPIC,
    bootstrap_servers=BOOTSTRAP,
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    auto_offset_reset="earliest",
)

counter = Counter()
for msg in consumer:
    e = msg.value
    counter[e["event_type"]] += 1
    print(f"收到 {e['event_type']} 事件，累计计数: {dict(counter)}")
