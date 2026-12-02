"""
Redis 缓存示例：把昂贵的查询结果缓存到 Redis，设置过期时间，减少重复计算。

依赖：pip install redis
前置：Redis 已启动（见 docker-compose.yml）。
运行：python 06_bigdata_stack/redis/redis_cache.py
"""
import time

import redis

r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)


def get_category_gmv(category: str) -> float:
    """优先读缓存；未命中则计算后写入缓存（60 秒过期）。"""
    key = f"gmv:{category}"
    cached = r.get(key)
    if cached is not None:
        print(f"[命中缓存] {category}: {cached}")
        return float(cached)

    # 模拟一次昂贵的计算或数据库查询
    time.sleep(1)
    gmv = round(sum((i % 10) * 3.3 for i in range(100)), 2)
    r.set(key, gmv, ex=60)  # ex=60 表示 60 秒后自动过期
    print(f"[计算并写入] {category}: {gmv}")
    return gmv


get_category_gmv("electronics")
get_category_gmv("electronics")  # 第二次命中缓存
