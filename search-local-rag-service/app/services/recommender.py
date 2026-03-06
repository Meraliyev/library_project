from __future__ import annotations

from typing import Dict, List


class RecommendationService:
    def recommend(self, units: List[Dict], outcome_maps: Dict[str, List[Dict]], target_outcomes: List[str], interactions: List[Dict], n: int) -> List[Dict]:
        interacted = {x["unit_id"] for x in interactions}
        scored = []

        for u in units:
            if u["unit_id"] in interacted:
                continue

            maps = outcome_maps.get(u["unit_id"], [])
            coverage = 0.0
            matched = []
            evidence = []
            for m in maps:
                if m["outcome_id"] in target_outcomes:
                    matched.append(m["outcome_id"])
                    coverage += float(m["oas"])
                    evidence.extend(m.get("evidence_spans", []))

            if coverage <= 0.0:
                continue

            scored.append({
                "unit_id": u["unit_id"],
                "title": u["title"],
                "score": coverage,
                "target_outcomes": matched,
                "evidence": evidence[:5],
                "reasons": [f"coverage={round(coverage, 4)}"],
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:n]
