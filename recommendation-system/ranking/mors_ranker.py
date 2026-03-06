from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from .feature_store import FeatureVector


@dataclass
class MORSResult:
    mors: float
    factors: Dict[str, float]


class MORSRanker:
    """MORS score."""

    def __init__(self, lambda_1: float, lambda_2: float, lambda_3: float, lambda_4: float, lambda_5: float):
        self.l1 = float(lambda_1)
        self.l2 = float(lambda_2)
        self.l3 = float(lambda_3)
        self.l4 = float(lambda_4)
        self.l5 = float(lambda_5)

    def score(self, fv: FeatureVector) -> MORSResult:
        mors = (
            self.l1 * fv.gap_gain
            + self.l2 * fv.demand
            + self.l3 * fv.kk
            + self.l4 * fv.freshness
            - self.l5 * fv.dup_risk
        )
        return MORSResult(
            mors=float(mors),
            factors={
                "gap_gain": float(fv.gap_gain),
                "demand": float(fv.demand),
                "kk": float(fv.kk),
                "freshness": float(fv.freshness),
                "dup_risk": float(fv.dup_risk),
            },
        )
