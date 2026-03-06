from __future__ import annotations

from typing import Dict, List, Optional
from app.storage.db import Database


class AdaptiveEngine:
    def __init__(self, db: Database, k: float = 0.2):
        self.db = db
        self.k = float(k)

    def update_theta(self, learner_id: str, item_id: str, correct: bool, difficulty_b: float) -> float:
        theta_before = self.db.get_theta(learner_id)
        p = 1.0 / (1.0 + pow(2.718281828, -(theta_before - difficulty_b)))
        theta_after = theta_before + self.k * ((1.0 if correct else 0.0) - p)
        self.db.update_theta(learner_id, theta_before, theta_after, item_id, correct)
        return theta_after

    def pick_next(self, learner_id: str, items: List[Dict]) -> Optional[str]:
        theta = self.db.get_theta(learner_id)
        if not items:
            return None
        return sorted(items, key=lambda x: abs(theta - float(x.get("meta", {}).get("difficulty_b", 0.0))))[0]["id"]
