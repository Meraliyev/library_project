from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .mors_ranker import MORSResult
from .feature_store import FeatureVector


@dataclass
class FinalItem:
    topic_id: str
    mors: float
    factors: Dict[str, float]
    eligible: bool
    kk_ok: bool
    evidence: List[Dict]


def enforce_constraints(
    ranked: List[Tuple[str, MORSResult, FeatureVector]],
    *,
    top_n: int,
    kk_share_min: float,
    min_gap_delta: float,
    target_lang: str,
) -> List[FinalItem]:
    """Фильтр ограничений."""

    filtered: List[Tuple[str, MORSResult, FeatureVector]] = []
    for topic_id, mors_res, fv in ranked:
        if not fv.policy_ok:
            continue
        if fv.gap_gain < float(min_gap_delta):
            continue
        filtered.append((topic_id, mors_res, fv))

    out: List[FinalItem] = []
    kk_count = 0

    for topic_id, mors_res, fv in filtered:
        if len(out) >= top_n:
            break
        kk_ok = (target_lang == "kk" and fv.kk > 0.0) or (target_lang != "kk")
        if kk_ok and target_lang == "kk":
            kk_count += 1
        out.append(
            FinalItem(
                topic_id=topic_id,
                mors=mors_res.mors,
                factors=mors_res.factors,
                eligible=True,
                kk_ok=bool(kk_ok),
                evidence=[{"doc": "book:ml101", "span": [1234, 1370]}],
            )
        )

    if target_lang == "kk" and out:
        current_share = kk_count / len(out)
        if current_share < float(kk_share_min):
            needed = int((kk_share_min * len(out)) - kk_count + 0.9999)
            kk_pool = [(topic_id, mors_res, fv) for topic_id, mors_res, fv in filtered[len(out):] if fv.kk > 0.0]

            for i in range(len(out) - 1, -1, -1):
                if needed <= 0 or not kk_pool:
                    break
                if out[i].kk_ok:
                    continue
                topic_id, mors_res, fv = kk_pool.pop(0)
                out[i] = FinalItem(
                    topic_id=topic_id,
                    mors=mors_res.mors,
                    factors=mors_res.factors,
                    eligible=True,
                    kk_ok=True,
                    evidence=[{"doc": "book:kk-localization", "span": [100, 250]}],
                )
                needed -= 1

    return out
