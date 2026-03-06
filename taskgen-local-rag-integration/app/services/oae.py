from __future__ import annotations

from typing import Dict, List


class OutcomeAlignmentService:
    def align(self, item: Dict, outcomes: List[str]) -> Dict[str, float]:
        if not outcomes:
            return {}
        base = 0.8 if item.get("language") == "kk" else 0.7
        return {outcome: base for outcome in outcomes}
