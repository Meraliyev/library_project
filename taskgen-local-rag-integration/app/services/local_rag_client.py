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

    def upload_bytes(self, filename: str, content: bytes, content_type: str = "text/plain") -> Dict:
        files = {"file": (filename, content, content_type)}
        with httpx.Client(timeout=self.timeout) as client:
            r = client.post(f"{self.base_url}/upload", files=files)
            r.raise_for_status()
            return r.json()

    def build_evidence(self, question: str, top_k: int | None = None) -> List[Dict]:
        result = self.query(question=question, top_k=top_k)
        docs = result.get("relevant_documents", [])
        evidence = []
        for i, doc in enumerate(docs):
            evidence.append({
                "doc_id": str(doc.get("document_id", doc.get("source", "rag_doc"))),
                "chunk_id": str(doc.get("chunk_id", i)),
                "text": doc.get("content", doc.get("text", "")),
                "score": float(doc.get("score", 0.0)),
            })
        return evidence
