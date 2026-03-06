from __future__ import annotations

from typing import Dict, List


class KGNeighborsGenerator:
    """Кандидаты по графу."""

    name = "kg_neighbors"

    _neighbors = {
        "ds/cluster/k-means": ["ds/cluster/dbscan", "ml/unsupervised/pca"],
        "ml/supervised/logreg": ["ml/supervised/svm", "ds/intro/statistics"],
    }

    def generate(self, context: Dict) -> List[str]:
        seed = context.get("seed_topic", "ds/cluster/k-means")
        return self._neighbors.get(seed, [])
