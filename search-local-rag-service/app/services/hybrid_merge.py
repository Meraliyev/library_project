from __future__ import annotations

from typing import Dict, List

from app.core.settings import settings


class HybridMergeService:
    def merge(self, candidates: List[Dict]) -> List[Dict]:
        merged = []
        for c in candidates:
            score = settings.ANN_WEIGHT * float(c.get("ann_score", 0.0)) + settings.BM25_WEIGHT * float(c.get("bm25_score", 0.0))
            merged.append({**c, "hybrid_score": score})
        merged.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return merged
