from __future__ import annotations

from typing import Dict, List


class CollaborativeGenerator:
    """Кандидаты по ко-просмотрам."""

    name = "collaborative"

    def generate(self, context: Dict) -> List[str]:
        return [
            "ds/cluster/k-means",
            "ds/cluster/dbscan",
            "ml/unsupervised/pca",
        ]
