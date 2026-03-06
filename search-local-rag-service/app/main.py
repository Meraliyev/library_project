from __future__ import annotations

import logging

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

from app.api.schemas import (
    IngestUnitRequest,
    OutcomeMapRequest,
    RecommendationRequest,
    RecommendationResponse,
    SearchRequest,
    SearchResponse,
    ValidateRequest,
)
from app.core.logging import RequestContextMiddleware, setup_logging
from app.core.settings import settings
from app.services.local_rag_client import LocalRAGClient
from app.services.orchestrator import SearchOrchestrator
from app.services.policy import PolicyService
from app.services.recommender import RecommendationService
from app.storage.db import Database


setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("search")

app = FastAPI(title="Search 2.1 + local RAG")
app.add_middleware(RequestContextMiddleware)

db = Database(settings.DB_URL)
db.create_tables()

rag = LocalRAGClient()
orchestrator = SearchOrchestrator(db=db, rag=rag)
recommender = RecommendationService()
policy = PolicyService()


@app.get("/health")
def health():
    try:
        rag_health = rag.health()
    except Exception as e:
        rag_health = {"status": "down", "details": str(e)}
    return {"status": "ok", "rag": rag_health}


@app.post("/rag/upload")
async def rag_upload(file: UploadFile = File(...)):
    content = await file.read()
    result = rag.upload_bytes(filename=file.filename, content=content, content_type=file.content_type or "text/plain")
    return JSONResponse(content=result)


@app.get("/rag/documents")
def rag_documents():
    return rag.list_documents()


@app.delete("/rag/documents/{document_id}")
def rag_delete_document(document_id: str):
    return rag.delete_document(document_id)


@app.post("/ingest/unit")
def ingest_unit(req: IngestUnitRequest):
    db.upsert_unit(req.model_dump())
    return {"status": "ok", "unit_id": req.unit_id}


@app.post("/ingest/outcome-map")
def ingest_outcome_map(req: OutcomeMapRequest):
    db.upsert_outcome(outcome_id=req.outcome_id)
    db.upsert_outcome_map(req.model_dump())
    return {"status": "ok", "unit_id": req.unit_id, "outcome_id": req.outcome_id}


@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest):
    logger.info("search_started", extra={"extra_data": {"query": req.query, "top_k": req.top_k}})
    items = orchestrator.search(
        query=req.query,
        top_k=req.top_k,
        outcomes=req.outcomes,
        user_roles=[settings.DEFAULT_USER_ROLE],
        user_age=settings.DEFAULT_USER_AGE,
    )
    if req.user_id:
        for item in items[: min(5, len(items))]:
            db.add_interaction(user_id=req.user_id, unit_id=item["unit_id"], event_type="view", value=1.0, context={"query": req.query})
    return {"query": req.query, "items": items}


@app.post("/recommendations", response_model=RecommendationResponse)
def recommendations(req: RecommendationRequest):
    units = db.list_all_units()
    units = policy.filter(units, user_roles=[settings.DEFAULT_USER_ROLE], user_age=settings.DEFAULT_USER_AGE)
    outcome_maps = db.get_outcome_maps([u["unit_id"] for u in units], req.target_outcomes)
    interactions = db.get_user_interactions(req.user_id)
    items = recommender.recommend(units=units, outcome_maps=outcome_maps, target_outcomes=req.target_outcomes, interactions=interactions, n=req.n)
    return {"items": items}


@app.post("/validate")
def validate(req: ValidateRequest):
    item = db.get_unit(req.item_id) if req.item_id else req.item
    if item is None:
        return {"ok": False, "reasons": ["Item not found"]}
    return {"ok": True, "reasons": ["Unit exists"]}


@app.get("/units")
def list_units():
    return {"items": db.list_all_units()}
