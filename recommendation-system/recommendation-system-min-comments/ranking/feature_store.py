from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from storage.postgres import PostgresStore
from storage.redis_store import RedisStore


@dataclass
class FeatureVector:
    gap_gain: float
    demand: float
    kk: float
    freshness: float
    dup_risk: float
    policy_ok: bool


class FeatureStore:
    """Признаки для ранжирования."""

    def __init__(self, redis_store: Optional[RedisStore], pg: PostgresStore):
        self.redis = redis_store
        self.pg = pg

    def get_features(self, topic_id: str, context: Dict) -> FeatureVector:
        lang = context.get("lang", "kk")
        return FeatureVector(
            gap_gain=self._gap_gain(context, lang),
            demand=self._demand(topic_id),
            kk=self._kk_boost(topic_id, lang),
            freshness=self._freshness(topic_id),
            dup_risk=self._dup_risk(topic_id),
            policy_ok=True,
        )

    def _gap_gain(self, context: Dict, lang: str) -> float:
        clo = context.get("clo", [])
        if not clo:
            return 0.0

        gaps = []
        for outcome_id in clo:
            g = self.pg.get_lo_gap(outcome_id, lang)
            if g is not None:
                gaps.append(g)

        if not gaps:
            return 0.25

        avg_gap = sum(gaps) / len(gaps)
        return max(0.0, min(1.0, avg_gap))

    def _demand(self, topic_id: str) -> float:
        if self.redis:
            key = f"demand:{topic_id}"
            raw = self.redis.client.get(key)
            if raw is None:
                self.redis.client.set(key, "0.10", ex=24 * 3600)
                return 0.10
            return max(0.0, min(1.0, float(raw)))
        return 0.10

    def _kk_boost(self, topic_id: str, lang: str) -> float:
        if lang != "kk":
            return 0.0
        return 0.18 if ("statistics" in topic_id or "bayes" in topic_id) else 0.10

    def _freshness(self, topic_id: str) -> float:
        h = abs(hash(topic_id)) % 1000
        return 0.05 + (h / 1000.0) * 0.25

    def _dup_risk(self, topic_id: str) -> float:
        if "/cluster/" in topic_id:
            return 0.12
        if "/supervised/" in topic_id:
            return 0.10
        return 0.08
