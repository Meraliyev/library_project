# TaskGen + local-based-rag

Эта версия TaskGen внешний RAG backend.

Основа интеграции:
- RAG сервис поднимается отдельно
- TaskGen не хранит свой retrieval index
- TaskGen получает context/evidence через RAG API
- затем передаёт evidence в LLM для генерации задания

Репозиторий local-based-rag описывает локальную RAG систему на **Ollama + FAISS + FastAPI** с endpoint'ами:
- `POST /upload`
- `POST /query`
- `GET /documents`
- `DELETE /documents/{id}`
- `GET /health` citeturn0view0turn2view0turn2view1turn2view2

## Архитектура

```text
Teacher / LMS
    |
    v
TaskGen API
    |
    +--> Local RAG Client ----> local-based-rag service
    |                              |
    |                              +--> Ollama embeddings
    |                              +--> FAISS index
    |                              +--> Ollama generation/query
    |
    +--> Template Service
    +--> LLM Gateway
    +--> Validation
    +--> Item Bank
    +--> Adaptive Engine
```

## Как это работает

### 1. Индексация
Сначала документы загружаются в `local-based-rag` через его `/upload`.

### 2. Генерация задания
`POST /generate` в TaskGen:
1. отправляет topic в RAG `/query`
2. получает ответ и релевантные документы
3. превращает документы в `evidence`
4. строит prompt
5. вызывает LLM provider
6. валидирует item
7. сохраняет item в bank

### 3. Ассемблирование и adaptive flow
Остальная логика TaskGen не меняется:
- assemble по blueprint
- validate
- adaptive response

## Переменные окружения

```env
RAG_API_BASE_URL=http://localhost:8000
RAG_TOP_K=3

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
OPENAI_BASE_URL=https://api.openai.com/v1

ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
ANTHROPIC_BASE_URL=https://api.anthropic.com

GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma2:9b
```

## Запуск

### 1. Запустите local-based-rag
Отдельно поднимите сервис из репозитория `BeketML/local-based-rag`.

### 2. Запустите TaskGen
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8001
```

## Пример

### Загрузка документа в RAG через TaskGen proxy
```bash
curl -X POST "http://127.0.0.1:8001/rag/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_example.txt"
```

### Генерация задания
```bash
curl -X POST "http://127.0.0.1:8001/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "language": "kk",
    "format": "mcq",
    "topic": "RAG",
    "outcomes": ["CLO-1"],
    "constraints": {"difficulty": "medium", "time_limit": 120},
    "provider": "openai"
  }'
```
