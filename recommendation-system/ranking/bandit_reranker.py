from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple
import numpy as np

from .feature_store import FeatureVector


@dataclass
class BanditScoredItem:
    topic_id: str
    bandit_score: float
    fv: FeatureVector


class LinUCB:
    """Минимальный LinUCB."""

    def __init__(self, alpha: float, dim: int):
        self.alpha = float(alpha)
        self.dim = int(dim)
        self.A = np.identity(self.dim)
        self.b = np.zeros((self.dim, 1))

    def select(self, x: np.ndarray) -> float:
        A_inv = np.linalg.inv(self.A)
        theta = A_inv @ self.b
        mean = float((theta.T @ x)[0, 0])
        conf = float(self.alpha * np.sqrt((x.T @ A_inv @ x)[0, 0]))
        return mean + conf

    def update(self, x: np.ndarray, reward: float) -> None:
        self.A += x @ x.T
        self.b += float(reward) * x


class BanditReRanker:
    """Онлайн-пересортировка."""

    def __init__(self, bandit: LinUCB):
        self.bandit = bandit

    @staticmethod
    def _to_vector(fv: FeatureVector) -> np.ndarray:
        return np.array([fv.gap_gain, fv.demand, fv.kk, fv.freshness, fv.dup_risk], dtype=float).reshape(-1, 1)

    def rerank(self, items: List[Tuple[str, FeatureVector]]) -> List[BanditScoredItem]:
        scored: List[BanditScoredItem] = []
        for topic_id, fv in items:
            s = self.bandit.select(self._to_vector(fv))
            scored.append(BanditScoredItem(topic_id=topic_id, bandit_score=float(s), fv=fv))
        scored.sort(key=lambda it: it.bandit_score, reverse=True)
        return scored

    def update_from_feedback(self, fv: FeatureVector, reward: float) -> None:
        self.bandit.update(self._to_vector(fv), reward=reward)
