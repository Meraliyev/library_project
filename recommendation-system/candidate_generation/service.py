from __future__ import annotations

from typing import Dict, List
from .base import CandidateGenerator


class CandidateService:
    def __init__(self, generators: List[CandidateGenerator]):
        self.generators = generators

    def generate(self, context: Dict) -> List[str]:
        seen = set()
        out: List[str] = []
        for g in self.generators:
            for cid in g.generate(context):
                if cid not in seen:
                    seen.add(cid)
                    out.append(cid)
        return out
