from __future__ import annotations

from typing import Dict, List


class ValidationService:
    def validate(self, item: Dict, outcomes: List[str], rules: List[str]) -> Dict:
        checks = {}
        reasons = []
        scores = {}

        if "structure" in rules:
            ok = bool(item.get("stem")) and item.get("format") in {"mcq", "open", "cloze", "matching"}
            if item.get("format") == "mcq":
                ok = ok and len(item.get("options", [])) == 4 and "answer_idx" in item.get("answer", {})
            checks["structure"] = ok
            scores["structure"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("Invalid structure")

        if "answerability" in rules:
            ok = len(item.get("evidence", [])) > 0
            checks["answerability"] = ok
            scores["answerability"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("No evidence")

        if "lo_align" in rules:
            ok = len(outcomes) > 0 and len(item.get("meta", {}).get("alignments", {})) > 0
            checks["lo_align"] = ok
            scores["lo_align"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("No LO alignment")

        if "bloom" in rules:
            ok = item.get("meta", {}).get("bloom_level", "understand") in {"remember", "understand", "apply", "analyze", "evaluate", "create"}
            checks["bloom"] = ok
            scores["bloom"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("Invalid Bloom level")

        if "kk_lint" in rules:
            ok = item.get("language") == "kk"
            checks["kk_lint"] = ok
            scores["kk_lint"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("Language is not kk")

        if "duplicate" in rules:
            ok = len((item.get("stem") or "").strip()) > 8
            checks["duplicate"] = ok
            scores["duplicate"] = 1.0 if ok else 0.0
            if not ok:
                reasons.append("Potential duplicate")

        return {"ok": all(checks.values()) if checks else False, "checks": checks, "reasons": reasons, "scores": scores}
