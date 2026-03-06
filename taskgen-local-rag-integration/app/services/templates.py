from __future__ import annotations

from typing import Dict, List
from app.core.settings import settings


class TemplateService:
    def build_messages(self, language: str, fmt: str, topic: str, outcomes: List[str], citations: List[Dict], difficulty: str) -> List[Dict]:
        context = "\n".join([f"[{c['doc_id']}:{c['chunk_id']}] {c['text']}" for c in citations])

        system = (
            "You generate assessment items as strict JSON. "
            "Return only valid JSON with keys: "
            "id,state,format,language,stem,options,answer,evidence,meta. "
            "Use only supplied evidence. No markdown."
        )

        user = (
            f"template_version={settings.TEMPLATE_VERSION}\n"
            f"language={language}\n"
            f"format={fmt}\n"
            f"topic={topic}\n"
            f"difficulty={difficulty}\n"
            f"outcomes={','.join(outcomes)}\n"
            "rules:\n"
            "- mcq => exactly 4 options and answer.answer_idx\n"
            "- open => answer.keywords\n"
            "- cloze => answer.text\n"
            "- matching => answer.pairs\n"
            "- keep output answerable\n"
            f"context:\n{context}"
        )
        return [{"role": "system", "content": system}, {"role": "user", "content": user}]
