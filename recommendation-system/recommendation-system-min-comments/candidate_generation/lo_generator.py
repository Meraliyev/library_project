from __future__ import annotations

from typing import Dict, List


class LOAwareGenerator:
    """Кандидаты по CLO."""

    name = "lo_aware"

    def __init__(self, tau: float = 0.6):
        self.tau = tau
        self._oas = {
            "CLO-1": [("ds/intro/statistics", 0.8), ("ds/probability/bayes", 0.7)],
            "CLO-2": [("ds/cluster/k-means", 0.85), ("ds/cluster/hdbscan", 0.65)],
            "CLO-3": [("ml/supervised/logreg", 0.8), ("ml/supervised/svm", 0.62)],
            "CLO-4": [("ml/unsupervised/pca", 0.78), ("ml/unsupervised/autoencoders", 0.66)],
        }

    def generate(self, context: Dict) -> List[str]:
        clo = context.get("clo", [])
        out: List[str] = []
        for outcome in clo:
            for topic_id, score in self._oas.get(outcome, []):
                if score >= self.tau:
                    out.append(topic_id)
        return out
