from __future__ import annotations

from typing import Dict, List

from app.services.local_rag_client import LocalRAGClient
from app.services.hybrid_merge import HybridMergeService
from app.services.reranker import RerankerService
from app.services.oae import OutcomeAlignmentEngine
from app.services.policy import PolicyService
from app.storage.db import Database


class SearchOrchestrator:
    def __init__(self, db: Database, rag: LocalRAGClient):
        self.db = db
        self.rag = rag
        self.hybrid = HybridMergeService()
        self.reranker = RerankerService()
        self.oae = OutcomeAlignmentEngine()
        self.policy = PolicyService()

    def search(self, query: str, top_k: int, outcomes: List[str], user_roles: List[str], user_age: int) -> List[Dict]:
        candidates = self.rag.retrieve_candidates(query=query, top_k=max(40, top_k))
        metadata_units = {u["unit_id"]: u for u in self.db.list_all_units()}

        hydrated = []
        for c in candidates:
            unit = metadata_units.get(c["unit_id"])
            if unit:
                hydrated.append({**c, **unit, "reasons": ["retrieved_from_local_rag"]})
            else:
                hydrated.append({
                    **c,
                    "license": "campus",
                    "audience_age": 18,
                    "language": "kk",
                    "reasons": ["retrieved_from_local_rag", "metadata_fallback"],
                    "snippet": c.get("text", "")[:240],
                })

        merged = self.hybrid.merge(hydrated)
        reranked = self.reranker.rerank(query, merged)
        outcome_maps = self.db.get_outcome_maps([x["unit_id"] for x in reranked], outcomes)
        annotated = self.oae.annotate(reranked, outcome_maps, outcomes)
        filtered = self.policy.filter(annotated, user_roles=user_roles, user_age=user_age)

        response = []
        for x in filtered[:top_k]:
            response.append({
                "unit_id": x["unit_id"],
                "title": x.get("title", x["unit_id"]),
                "score": float(x["score"]),
                "language": x.get("language", "kk"),
                "license": x.get("license", "campus"),
                "matched_outcomes": x.get("matched_outcomes", []),
                "evidence": x.get("evidence", []),
                "reasons": x.get("reasons", []),
                "snippet": x.get("text", "")[:240],
            })
        return response
