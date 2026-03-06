# Search 2.1 + local RAG

Детальная reference-реализация локально развёртываемого сервиса поиска и рекомендаций ресурсов,
построенного по архитектурному отчёту **Search 2.1** и интегрированного с локальным RAG backend.

Сервис реализует:
- `POST /search`
- `POST /recommendations`
- гибридный pipeline: local RAG retrieval + lexical score + rerank + OAE annotate + policy filter
- локальное хранение metadata / outcome_map / interactions
- explainability: evidence spans, matched outcomes, reasons
- on-prem стиль интеграции без обязательной зависимости от облака

## Архитектура

Отчёт задаёт on-prem микросервисную архитектуру с API-шлюзом, оркестратором запросов,
Vector DB, OpenSearch, Outcome Alignment Engine, PostgreSQL, MinIO, Redis и шиной событий.
Запросный pipeline описан как:
1. ANN search
2. BM25 search
3. hybrid merge
4. rerank
5. OAE annotate
6. policy filtering
7. top-k response with evidence

В этой реализации:
- роль **Vector DB + OpenSearch retrieval** выполняет внешний **local-based-rag**
- роль **Orchestrator** выполняет `app/main.py + services/*`
- роль **OAE** выполняет `app/services/oae.py`
- роль **Metadata/Postgres** выполняет `app/storage/db.py`
- роль **Policy filter** выполняет `app/services/policy.py`
- роль **Recommendation service** выполняет `app/services/recommender.py`

## Mapping на Search 2.1

### Из отчёта
- микросервисы: API gateway / orchestrator / OAE / OpenSearch / Vector DB / metadata / cache / recommender fileciteturn3file0
- pipeline: `ANN + BM25 -> HybridMerge -> CrossEncoder Rerank -> OAE.Annotate -> PolicyFilter` fileciteturn3file0
- entities: `content`, `unit`, `unit_meta`, `outcome`, `outcome_map`, `embedding`, `interaction` fileciteturn3file0
- API: `POST /search`, `POST /recommendations` fileciteturn3file0
- explainability: `matched outcomes`, `evidence spans`, `KG links`, reasons fileciteturn3file0
- on-prem, multilingual, LO-oriented architecture and policy controls fileciteturn3file0

### В коде
- `/search` — гибридный поиск с OAE и policy
- `/recommendations` — подбор ресурсов под target outcomes
- `/ingest/unit`, `/ingest/outcome-map` — загрузка metadata и outcome alignment
- `LocalRAGClient` — внешний retrieval backend
- `SearchOrchestrator` — склейка pipeline
- `OutcomeAlignmentEngine` — OAS + evidence annotation
- `PolicyService` — license / role / audience filtering
- `RecommendationService` — ranking by LO coverage and interaction priors

## Зависимость от local-based-rag

Ожидается отдельно поднятый local RAG сервис, совместимый с:
- `POST /upload`
- `POST /query`
- `GET /documents`
- `DELETE /documents/{id}`
- `GET /health`

Search service использует его как retrieval backend:
- query отправляется в RAG
- relevant documents превращаются в candidate units/evidence
- затем выполняются merge/rerank/OAE/policy

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d
uvicorn app.main:app --reload --port 8010
```

## Пример search

```bash
curl -X POST "http://127.0.0.1:8010/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "кластерлеу",
    "top_k": 10,
    "outcomes": ["CLO-2"],
    "course_id": "DS201",
    "user_id": "u123",
    "explain": true
  }'
```

## Пример recommendations

```bash
curl -X POST "http://127.0.0.1:8010/recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u123",
    "target_outcomes": ["CLO-3","CLO-5"],
    "course_id": "DS201",
    "n": 10
  }'
```
