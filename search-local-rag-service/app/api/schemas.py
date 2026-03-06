from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=20, ge=1, le=100)
    outcomes: List[str] = Field(default_factory=list)
    course_id: Optional[str] = None
    user_id: Optional[str] = None
    explain: bool = True


class RecommendationRequest(BaseModel):
    user_id: str
    target_outcomes: List[str] = Field(default_factory=list)
    course_id: Optional[str] = None
    n: int = Field(default=10, ge=1, le=100)


class IngestUnitRequest(BaseModel):
    unit_id: str
    content_id: str
    title: str
    text: str
    language: str = "kk"
    license: str = "campus"
    audience_age: int = 18
    subject_tags: List[str] = Field(default_factory=list)
    difficulty: Optional[str] = None
    source_uri: Optional[str] = None


class OutcomeMapRequest(BaseModel):
    unit_id: str
    outcome_id: str
    oas: float = Field(default=0.0, ge=0.0, le=1.0)
    evidence_spans: List[Dict[str, Any]] = Field(default_factory=list)
    method: str = "precomputed"
    model_ver: str = "v1"


class SearchHit(BaseModel):
    unit_id: str
    title: str
    score: float
    language: str
    license: str
    matched_outcomes: List[str] = Field(default_factory=list)
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    snippet: str = ""


class SearchResponse(BaseModel):
    query: str
    items: List[SearchHit] = Field(default_factory=list)


class RecommendationItem(BaseModel):
    unit_id: str
    title: str
    score: float
    target_outcomes: List[str] = Field(default_factory=list)
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    items: List[RecommendationItem] = Field(default_factory=list)
