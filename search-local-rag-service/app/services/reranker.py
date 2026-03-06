from __future__ import annotations

from typing import Dict, List

from app.core.settings import settings


class RerankerService:
    def rerank(self, query: str, candidates: List[Dict]) -> List[Dict]:
        q = (query or "").lower()
        rescored = []
        for c in candidates:
            text = c.get("text", "").lower()
            title = c.get("title", "").lower()
            bonus = 0.0
            if q and q in text:
                bonus += settings.RERANK_BONUS_TEXT
            if q and q in title:
                bonus += settings.RERANK_BONUS_TOPIC
            rescored.append({**c, "score": float(c["hybrid_score"] + bonus)})
        rescored.sort(key=lambda x: x["score"], reverse=True)
        return rescored
