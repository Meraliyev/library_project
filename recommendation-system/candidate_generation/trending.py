from __future__ import annotations

from typing import Dict, List
import datetime as dt


class TrendingGenerator:
    """Кандидаты по тренду."""

    name = "trending"

    def generate(self, context: Dict) -> List[str]:
        month = dt.datetime.utcnow().month
        if month % 2 == 0:
            return ["ds/probability/bayes", "ml/supervised/logreg", "ml/supervised/svm"]
        return ["ds/intro/statistics", "ml/unsupervised/pca", "ds/cluster/hdbscan"]
