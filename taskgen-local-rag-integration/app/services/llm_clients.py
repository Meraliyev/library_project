from __future__ import annotations

from typing import Any, Dict, List
import httpx

from app.core.settings import settings
from app.services.normalization import extract_json, normalize_item


def _fallback(language: str, fmt: str, topic: str, citations: List[Dict], provider: str, model_name: str) -> Dict[str, Any]:
    payload = {
        "id": "fallback_item",
        "state": "draft",
        "format": fmt,
        "language": language,
        "stem": f"{topic or 'Тақырып'} бойынша тапсырма",
        "options": [],
        "answer": {},
        "evidence": citations,
        "meta": {"provider": provider, "model_name": model_name, "fallback": True},
    }
    if fmt == "mcq":
        payload["stem"] = f"{topic or 'Тақырып'} бойынша дұрыс жауапты таңдаңыз."
        payload["options"] = ["Дұрыс жауап", "Қате 1", "Қате 2", "Қате 3"]
        payload["answer"] = {"answer_idx": 0}
    elif fmt == "open":
        payload["answer"] = {"keywords": ["анықтама", "мысал"]}
    elif fmt == "cloze":
        payload["answer"] = {"text": "дұрыс жауап"}
    else:
        payload["options"] = ["A", "B", "C", "D"]
        payload["answer"] = {"pairs": {"A": "1"}}
    return payload


class OpenAIClient:
    model_name = property(lambda self: settings.OPENAI_MODEL)

    def generate(self, messages: List[Dict], language: str, fmt: str, topic: str, citations: List[Dict]) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": messages,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        with httpx.Client(timeout=90.0) as client:
            r = client.post(f"{settings.OPENAI_BASE_URL}/chat/completions", headers=headers, json=payload)
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"]
        return normalize_item(extract_json(text), language=language, fmt=fmt, citations=citations, provider="openai", model_name=settings.OPENAI_MODEL)


class AnthropicClient:
    model_name = property(lambda self: settings.ANTHROPIC_MODEL)

    def generate(self, messages: List[Dict], language: str, fmt: str, topic: str, citations: List[Dict]) -> Dict[str, Any]:
        headers = {"x-api-key": settings.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01"}
        system = ""
        user_parts = []
        for m in messages:
            if m["role"] == "system":
                system = m["content"]
            elif m["role"] == "user":
                user_parts.append({"type": "text", "text": m["content"]})
        payload = {"model": settings.ANTHROPIC_MODEL, "max_tokens": 1200, "temperature": 0.2, "system": system, "messages": [{"role": "user", "content": user_parts}]}
        with httpx.Client(timeout=90.0) as client:
            r = client.post(f"{settings.ANTHROPIC_BASE_URL}/v1/messages", headers=headers, json=payload)
            r.raise_for_status()
            text = "".join(x["text"] for x in r.json()["content"] if x["type"] == "text")
        return normalize_item(extract_json(text), language=language, fmt=fmt, citations=citations, provider="anthropic", model_name=settings.ANTHROPIC_MODEL)


class GeminiClient:
    model_name = property(lambda self: settings.GEMINI_MODEL)

    def generate(self, messages: List[Dict], language: str, fmt: str, topic: str, citations: List[Dict]) -> Dict[str, Any]:
        payload = {
            "contents": [{"role": "user", "parts": [{"text": "\n\n".join(m["content"] for m in messages)}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }
        url = f"{settings.GEMINI_BASE_URL}/models/{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        with httpx.Client(timeout=90.0) as client:
            r = client.post(url, json=payload)
            r.raise_for_status()
            text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        return normalize_item(extract_json(text), language=language, fmt=fmt, citations=citations, provider="gemini", model_name=settings.GEMINI_MODEL)


class OllamaClient:
    model_name = property(lambda self: settings.OLLAMA_MODEL)

    def generate(self, messages: List[Dict], language: str, fmt: str, topic: str, citations: List[Dict]) -> Dict[str, Any]:
        payload = {"model": settings.OLLAMA_MODEL, "messages": messages, "stream": False, "format": "json", "options": {"temperature": 0.2}}
        with httpx.Client(timeout=90.0) as client:
            r = client.post(f"{settings.OLLAMA_BASE_URL}/api/chat", json=payload)
            r.raise_for_status()
            text = r.json()["message"]["content"]
        return normalize_item(extract_json(text), language=language, fmt=fmt, citations=citations, provider="ollama", model_name=settings.OLLAMA_MODEL)


class LLMGateway:
    def __init__(self):
        self.clients = {
            "openai": OpenAIClient(),
            "anthropic": AnthropicClient(),
            "gemini": GeminiClient(),
            "ollama": OllamaClient(),
        }

    def generate(self, provider: str, messages: List[Dict], language: str, fmt: str, topic: str, citations: List[Dict]) -> Dict[str, Any]:
        client = self.clients[provider]
        try:
            return client.generate(messages, language, fmt, topic, citations)
        except Exception:
            return _fallback(language, fmt, topic, citations, provider=provider, model_name=getattr(client, "model_name"))
