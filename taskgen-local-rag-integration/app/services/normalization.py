from __future__ import annotations

import json
import re
import uuid
from typing import Any, Dict, List


def extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON found")
    return json.loads(match.group(0))


def normalize_item(raw: Dict[str, Any], *, language: str, fmt: str, citations: List[Dict], provider: str, model_name: str) -> Dict[str, Any]:
    item = dict(raw)
    item.setdefault("id", f"it_{uuid.uuid4().hex[:10]}")
    item.setdefault("state", "draft")
    item.setdefault("format", fmt)
    item.setdefault("language", language)
    item.setdefault("stem", "")
    item.setdefault("options", [])
    item.setdefault("answer", {})
    item.setdefault("evidence", citations)
    item.setdefault("meta", {})
    if fmt == "mcq":
        opts = list(item.get("options") or [])
        while len(opts) < 4:
            opts.append(f"Option {len(opts)+1}")
        item["options"] = opts[:4]
        item["answer"].setdefault("answer_idx", 0)
    elif fmt == "open":
        item["answer"].setdefault("keywords", ["анықтама"])
    elif fmt == "cloze":
        item["answer"].setdefault("text", "дұрыс жауап")
    elif fmt == "matching":
        item["answer"].setdefault("pairs", {"A": "1"})
    item["meta"]["provider"] = provider
    item["meta"]["model_name"] = model_name
    return item
