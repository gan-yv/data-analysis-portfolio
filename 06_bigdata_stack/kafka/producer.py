"""
Kafka 生产者示例：把模拟的用户行为事件写入 topic。

依赖：pip install kafka-python
前置：启动 Kafka broker（见 docker-compose.yml），并创建 user_events topic。
运行：python 06_bigdata_stack/kafka/producer.py
"""
import json
import random
import time

from kafka import KafkaProducer

BOOTSTRAP = "localhost:9092"
TOPIC = "user_events"

producer = KafkaProducer(
    bootstrap_servers=BOOTSTRAP,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

rng = random.Random(42)
event_types = ["view", "cart", "order"]

while True:
    event = {
        "user_id": rng.randint(1, 5000),
        "event_type": rng.choice(event_types),
        "product_id": rng.randint(1, 200),
        "ts": time.time(),
    }
    producer.send(TOPIC, value=event)
    print("发送:", event)
    time.sleep(0.5)
