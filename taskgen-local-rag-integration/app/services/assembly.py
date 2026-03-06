from __future__ import annotations

from typing import Dict, List


class AssemblyService:
    def assemble(self, items: List[Dict], blueprint: Dict) -> List[Dict]:
        outcome_targets = blueprint.get("outcome_targets", {})
        format_targets = blueprint.get("formats", {})
        selected = []
        outcome_count = {k: 0 for k in outcome_targets}
        format_count = {k: 0 for k in format_targets}

        for item in items:
            fmt = item["format"]
            if format_targets and format_count.get(fmt, 0) >= format_targets.get(fmt, 0):
                continue

            outcomes = item.get("outcomes", [])
            good = not outcome_targets
            for o in outcomes:
                if o in outcome_targets and outcome_count[o] < outcome_targets[o]:
                    good = True
                    break
            if not good:
                continue

            selected.append(item)
            if fmt in format_count:
                format_count[fmt] += 1
            for o in outcomes:
                if o in outcome_count and outcome_count[o] < outcome_targets[o]:
                    outcome_count[o] += 1
        return selected
