from __future__ import annotations

from typing import Dict, List
import httpx

from app.core.settings import settings


class LocalRAGClient:
    def __init__(self):
        self.base_url = settings.RAG_API_BASE_URL.rstrip("/")
        self.timeout = settings.RAG_TIMEOUT

    def health(self) -> Dict:
        with httpx.Client(timeout=self.timeout) as client:
            r = client.get(f"{self.base_url}/health")
            r.raise_for_status()
            return r.json()

    def upload_bytes(self, filename: str, content: bytes, content_type: str = "text/plain") -> Dict:
        with httpx.Client(timeout=self.timeout) as client:
            r = client.post(f"{self.base_url}/upload", files={"file": (filename, content, content_type)})
            r.raise_for_status()
            return r.json()

    def query(self, question: str, top_k: int | None = None) -> Dict:
        payload = {
            "question": question,
            "top_k": top_k or settings.RAG_TOP_K,
            "temperature": 0.2,
            "max_tokens": 512,
        }
        with httpx.Client(timeout=self.timeout) as client:
            r = client.post(f"{self.base_url}/query", json=payload)
            r.raise_for_status()
            return r.json()

    def list_documents(self) -> Dict:
        with httpx.Client(timeout=self.timeout) as client:
            r = client.get(f"{self.base_url}/documents")
            r.raise_for_status()
            return r.json()

    def delete_document(self, document_id: str) -> Dict:
        with httpx.Client(timeout=self.timeout) as client:
            r = client.delete(f"{self.base_url}/documents/{document_id}")
            r.raise_for_status()
            return r.json()

    def retrieve_candidates(self, query: str, top_k: int) -> List[Dict]:
        data = self.query(question=query, top_k=top_k)
        docs = data.get("relevant_documents", [])
        candidates = []
        for i, d in enumerate(docs):
            text = d.get("content", d.get("text", ""))
            doc_id = str(d.get("document_id", d.get("source", "rag_doc")))
            chunk_id = str(d.get("chunk_id", i))
            score = float(d.get("score", 0.0))
            candidates.append({
                "unit_id": doc_id,
                "chunk_id": chunk_id,
                "title": d.get("title", doc_id),
                "text": text,
                "ann_score": score,
                "bm25_score": 0.25 if query.lower() in text.lower() else 0.05,
                "evidence": [{"start": 0, "end": min(len(text), 240), "text": text[:240]}],
            })
        return candidates
