from __future__ import annotations

from typing import Dict, List, Protocol


class CandidateGenerator(Protocol):
    name: str

    def generate(self, context: Dict) -> List[str]:
        ...
