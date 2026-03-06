from __future__ import annotations

from typing import Dict, List


class OutcomeAlignmentEngine:
    def annotate(self, ranked: List[Dict], outcome_maps: Dict[str, List[Dict]], outcomes: List[str]) -> List[Dict]:
        out = []
        for item in ranked:
            maps = outcome_maps.get(item["unit_id"], [])
            matched = []
            evidence = list(item.get("evidence", []))
            reasons = list(item.get("reasons", []))
            bonus = 0.0

            for m in maps:
                if not outcomes or m["outcome_id"] in outcomes:
                    matched.append(m["outcome_id"])
                    bonus += 0.20 * float(m["oas"])
                    if m.get("evidence_spans"):
                        evidence.extend(m["evidence_spans"])
            if matched:
                reasons.append(f"matched_outcomes={','.join(matched)}")

            out.append({
                **item,
                "matched_outcomes": matched,
                "evidence": evidence[:5],
                "reasons": reasons,
                "score": float(item["score"] + bonus),
            })
        out.sort(key=lambda x: x["score"], reverse=True)
        return out
