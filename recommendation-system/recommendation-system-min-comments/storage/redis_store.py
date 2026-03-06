from __future__ import annotations

from typing import Any, Dict, Optional
import json
import redis


class RedisStore:
    def __init__(self, redis_url: str):
        self.client = redis.Redis.from_url(redis_url, decode_responses=True)

    def get_json(self, key: str) -> Optional[Dict[str, Any]]:
        raw = self.client.get(key)
        return None if raw is None else json.loads(raw)

    def set_json(self, key: str, value: Dict[str, Any], ttl_sec: int = 3600) -> None:
        self.client.set(key, json.dumps(value), ex=ttl_sec)
