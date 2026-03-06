from __future__ import annotations

from typing import Dict, List
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class ContentSimilarityGenerator:
    """Кандидаты по похожему контенту."""

    name = "content_similarity"

    def __init__(self):
        rng = np.random.default_rng(42)
        topics = [
            "ds/cluster/k-means",
            "ds/cluster/dbscan",
            "ds/cluster/hdbscan",
            "ds/intro/statistics",
            "ds/probability/bayes",
            "ml/supervised/logreg",
            "ml/supervised/svm",
            "ml/unsupervised/pca",
        ]
        self.embeddings = {t: rng.normal(size=(8,)).astype(float) for t in topics}

    def generate(self, context: Dict) -> List[str]:
        seed_topic = context.get("seed_topic") or ("ds/cluster/k-means" if context.get("clo") else "ds/intro/statistics")

        if seed_topic not in self.embeddings:
            return list(self.embeddings.keys())

        q = self.embeddings[seed_topic].reshape(1, -1)
        keys = list(self.embeddings.keys())
        mat = np.vstack([self.embeddings[k] for k in keys])
        sims = cosine_similarity(q, mat)[0]
        ranked = sorted(zip(keys, sims), key=lambda x: x[1], reverse=True)
        return [k for k, _ in ranked[:50]]
