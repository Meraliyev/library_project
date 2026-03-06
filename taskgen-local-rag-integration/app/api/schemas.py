from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal, Optional


class GenerateConstraints(BaseModel):
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    time_limit: int = Field(default=90, ge=10, le=7200)


class GenerateRequest(BaseModel):
    language: str = "kk"
    format: Literal["mcq", "open", "cloze", "matching"] = "mcq"
    outcomes: List[str] = Field(default_factory=list)
    topic: str = ""
    constraints: GenerateConstraints = Field(default_factory=GenerateConstraints)
    provider: Literal["openai", "anthropic", "gemini", "ollama"] = "openai"


class ValidateRequest(BaseModel):
    item_id: Optional[str] = None
    item: Optional[Dict[str, Any]] = None
    rules: List[str] = Field(default_factory=lambda: ["structure", "answerability", "bloom", "lo_align", "kk_lint", "duplicate"])


class Blueprint(BaseModel):
    outcome_targets: Dict[str, int] = Field(default_factory=dict)
    formats: Dict[str, int] = Field(default_factory=dict)
    time_budget: int = Field(default=1800, ge=60, le=14400)


class AssembleRequest(BaseModel):
    language: str = "kk"
    blueprint: Blueprint
    avoid_items: List[str] = Field(default_factory=list)


class AdaptiveResponseRequest(BaseModel):
    learner_id: str
    item_id: str
    correct: bool


class Evidence(BaseModel):
    doc_id: str
    chunk_id: str
    text: str
    score: float


class GeneratedItem(BaseModel):
    id: str
    state: str
    format: str
    language: str
    stem: str
    options: List[str] = Field(default_factory=list)
    answer: Dict[str, Any] = Field(default_factory=dict)
    evidence: List[Evidence] = Field(default_factory=list)
    meta: Dict[str, Any] = Field(default_factory=dict)


class ValidationResult(BaseModel):
    ok: bool
    checks: Dict[str, bool]
    reasons: List[str] = Field(default_factory=list)
    scores: Dict[str, float] = Field(default_factory=dict)


class AdaptiveResponseResult(BaseModel):
    learner_id: str
    theta: float
    next_item_id: Optional[str] = None


class RagQueryRequest(BaseModel):
    question: str
    top_k: int = 3
    temperature: float = 0.2
    max_tokens: int = 512
