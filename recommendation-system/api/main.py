from __future__ import annotations

from fastapi import FastAPI
from typing import Dict, List, Any, Tuple

from api.schemas import RecommendRequest, RecommendItem, FeedbackRequest
from api.settings import settings

from storage.postgres import PostgresStore
from storage.redis_store import RedisStore

from candidate_generation.service import CandidateService
from candidate_generation.lo_generator import LOAwareGenerator
from candidate_generation.content_similarity import ContentSimilarityGenerator
from candidate_generation.collaborative import CollaborativeGenerator
from candidate_generation.trending import TrendingGenerator
from candidate_generation.kg_neighbors import KGNeighborsGenerator

from ranking.feature_store import FeatureStore
from ranking.mors_ranker import MORSRanker
from ranking.bandit_reranker import LinUCB, BanditReRanker
from ranking.constraints import enforce_constraints

from feedback.exposure_logger import ExposureLogger
from feedback.feedback_processor import FeedbackProcessor, FeedbackEvent


app = FastAPI(title="Recommendation Extension 2.2 - Reference Implementation")

pg = PostgresStore(settings.DB_URL)
pg.create_tables()

try:
    redis_store = RedisStore(settings.REDIS_URL)
    redis_store.client.ping()
except Exception:
    redis_store = None

feature_store = FeatureStore(redis_store=redis_store, pg=pg)

candidate_service = CandidateService(
    generators=[
        LOAwareGenerator(tau=0.6),
        ContentSimilarityGenerator(),
        CollaborativeGenerator(),
        TrendingGenerator(),
        KGNeighborsGenerator(),
    ]
)

ranker = MORSRanker(
    lambda_1=settings.LAMBDA_1,
    lambda_2=settings.LAMBDA_2,
    lambda_3=settings.LAMBDA_3,
    lambda_4=settings.LAMBDA_4,
    lambda_5=settings.LAMBDA_5,
)

bandit = LinUCB(alpha=settings.BANDIT_ALPHA, dim=5)
bandit_reranker = BanditReRanker(bandit=bandit)

exposure_logger = ExposureLogger(pg=pg)
feedback_processor = FeedbackProcessor(pg=pg)

_LAST_FEATURES: Dict[str, Any] = {}


@app.get("/health")
def health():
    return {"status": "ok", "redis": bool(redis_store is not None)}


@app.post("/recommend/topics", response_model=List[RecommendItem])
def recommend_topics(req: RecommendRequest):
    context = {
        "plo": req.plo,
        "clo": req.clo,
        "lang": req.lang,
        "seed_topic": None,
    }

    candidates = candidate_service.generate(context)
    if not candidates:
        return []

    scored: List[Tuple[str, Any, Any]] = []
    for topic_id in candidates:
        fv = feature_store.get_features(topic_id, context)
        mors_res = ranker.score(fv)
        scored.append((topic_id, mors_res, fv))

    scored.sort(key=lambda x: x[1].mors, reverse=True)

    bandit_inputs = [(topic_id, fv) for (topic_id, _, fv) in scored]
    bandit_scored = bandit_reranker.rerank(bandit_inputs)

    mors_map = {topic_id: mors_res for (topic_id, mors_res, fv) in scored}
    fv_map = {topic_id: fv for (topic_id, mors_res, fv) in scored}
    reranked = [(it.topic_id, mors_map[it.topic_id], fv_map[it.topic_id]) for it in bandit_scored]

    final_items = enforce_constraints(
        reranked,
        top_n=req.top_n,
        kk_share_min=req.constraints.kk_share_min,
        min_gap_delta=req.constraints.min_gap_delta,
        target_lang=req.lang,
    )

    items_for_log = [{"topic_id": it.topic_id, "mors": it.mors, "factors": it.factors} for it in final_items]
    exposure_id = exposure_logger.log(context=context, items=items_for_log, propensity=0.5)

    response: List[RecommendItem] = []
    for it in final_items:
        topic_id = it.topic_id
        fv = fv_map[topic_id]
        _LAST_FEATURES[f"{exposure_id}:{topic_id}"] = fv

        response.append(
            RecommendItem(
                topic_id=topic_id,
                score={"mors": it.mors, "factors": it.factors},
                policy={"eligible": it.eligible, "kk_ok": it.kk_ok},
                evidence=it.evidence,
            )
        )

    if response:
        response[0].evidence.append({"doc": "exposure_id", "span": [exposure_id]})

    return response


@app.post("/feedback")
def feedback(req: FeedbackRequest):
    feedback_processor.record(
        FeedbackEvent(
            exposure_id=req.exposure_id,
            item_id=req.item_id,
            action=req.action,
            meta=req.meta,
        )
    )

    key = f"{req.exposure_id}:{req.item_id}"
    fv = _LAST_FEATURES.get(key)
    reward = 1.0 if req.action == "accepted" else 0.0

    if fv is not None:
        bandit_reranker.update_from_feedback(fv, reward=reward)

    return {"status": "ok"}
