from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal


class RecommendConstraints(BaseModel):
    kk_share_min: float = Field(default=0.35, ge=0.0, le=1.0)
    min_gap_delta: float = Field(default=0.15, ge=0.0, le=1.0)


class RecommendRequest(BaseModel):
    plo: List[str] = Field(default_factory=list)
    clo: List[str] = Field(default_factory=list)
    lang: str = Field(default="kk")
    top_n: int = Field(default=50, ge=1, le=500)
    constraints: RecommendConstraints = Field(default_factory=RecommendConstraints)


class EvidenceSpan(BaseModel):
    doc: str
    span: List[int | str] = Field(default_factory=list)


class ScoredFactors(BaseModel):
    gap_gain: float
    demand: float
    kk: float
    freshness: float
    dup_risk: float


class ScoreBlock(BaseModel):
    mors: float
    factors: ScoredFactors


class PolicyBlock(BaseModel):
    eligible: bool
    kk_ok: bool


class RecommendItem(BaseModel):
    topic_id: str
    score: ScoreBlock
    policy: PolicyBlock
    evidence: List[EvidenceSpan] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    exposure_id: str
    item_id: str
    action: Literal["accepted", "ignored", "dismissed"]
    meta: Dict[str, Any] = Field(default_factory=dict)
