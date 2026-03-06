from __future__ import annotations

import logging

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

from app.api.schemas import (
    AdaptiveResponseRequest,
    AdaptiveResponseResult,
    AssembleRequest,
    GenerateRequest,
    GeneratedItem,
    ValidateRequest,
    ValidationResult,
)
from app.core.logging import RequestContextMiddleware, setup_logging
from app.core.settings import settings
from app.storage.db import Database
from app.services.adaptive import AdaptiveEngine
from app.services.assembly import AssemblyService
from app.services.item_bank import ItemBankService
from app.services.llm_clients import LLMGateway
from app.services.local_rag_client import LocalRAGClient
from app.services.oae import OutcomeAlignmentService
from app.services.templates import TemplateService
from app.services.validation import ValidationService


setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("taskgen")

app = FastAPI(title="TaskGen + local-based-rag")
app.add_middleware(RequestContextMiddleware)

db = Database(settings.DB_URL)
db.create_tables()

rag = LocalRAGClient()
oae = OutcomeAlignmentService()
templates = TemplateService()
llm = LLMGateway()
validator = ValidationService()
item_bank = ItemBankService(db)
adaptive = AdaptiveEngine(db, k=settings.ELO_K)
assembly = AssemblyService()


@app.get("/health")
def health():
    rag_health = None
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


@app.post("/generate", response_model=GeneratedItem)
def generate(req: GenerateRequest):
    logger.info("generate_started", extra={"extra_data": {"provider": req.provider, "topic": req.topic}})

    evidence = rag.build_evidence(question=req.topic, top_k=settings.RAG_TOP_K)
    messages = templates.build_messages(
        language=req.language,
        fmt=req.format,
        topic=req.topic,
        outcomes=req.outcomes,
        citations=evidence,
        difficulty=req.constraints.difficulty,
    )

    item = llm.generate(
        provider=req.provider,
        messages=messages,
        language=req.language,
        fmt=req.format,
        topic=req.topic,
        citations=evidence,
    )

    alignments = oae.align(item, req.outcomes)
    item.setdefault("meta", {})
    item["meta"]["alignments"] = alignments
    item["meta"]["difficulty_b"] = {"easy": -0.7, "medium": 0.0, "hard": 0.7}[req.constraints.difficulty]
    item["meta"]["time_limit"] = req.constraints.time_limit
    item["meta"]["bloom_level"] = item["meta"].get("bloom_level", "understand")
    item["meta"]["template_version"] = settings.TEMPLATE_VERSION
    item["meta"]["rag_backend"] = "BeketML/local-based-rag"

    result = validator.validate(item=item, outcomes=req.outcomes, rules=["structure", "answerability", "lo_align", "bloom", "kk_lint", "duplicate"])
    item["state"] = "needs_review" if result["ok"] else "draft"

    item_bank.save(item, req.outcomes)
    logger.info("generate_completed", extra={"extra_data": {"item_id": item["id"], "state": item["state"]}})
    return item


@app.post("/validate", response_model=ValidationResult)
def validate(req: ValidateRequest):
    item = req.item if req.item is not None else item_bank.get(req.item_id) if req.item_id else None
    if item is None:
        return {"ok": False, "checks": {}, "reasons": ["Item not found"], "scores": {}}
    outcomes = item.get("outcomes", [])
    return validator.validate(item=item, outcomes=outcomes, rules=req.rules)


@app.post("/assemble")
def assemble(req: AssembleRequest):
    formats = list(req.blueprint.formats.keys())
    items = item_bank.list_for_blueprint(language=req.language, formats=formats, avoid_items=req.avoid_items)
    selected = assembly.assemble(items, blueprint=req.blueprint.model_dump())
    return {"items": selected, "count": len(selected)}


@app.post("/adaptive/response", response_model=AdaptiveResponseResult)
def adaptive_response(req: AdaptiveResponseRequest):
    item = item_bank.get(req.item_id)
    if item is None:
        return {"learner_id": req.learner_id, "theta": 0.0, "next_item_id": None}

    difficulty_b = float(item.get("meta", {}).get("difficulty_b", 0.0))
    theta = adaptive.update_theta(
        learner_id=req.learner_id,
        item_id=req.item_id,
        correct=req.correct,
        difficulty_b=difficulty_b,
    )

    pool = item_bank.list_for_blueprint(language=item["language"], formats=[item["format"]], avoid_items=[req.item_id])
    next_item_id = adaptive.pick_next(req.learner_id, pool)
    return {"learner_id": req.learner_id, "theta": theta, "next_item_id": next_item_id}
