from __future__ import annotations

from typing import Dict, List
from app.storage.db import Database


class ItemBankService:
    def __init__(self, db: Database):
        self.db = db

    def save(self, item: Dict, outcomes: List[str]) -> None:
        self.db.upsert_item(item, outcomes)

    def get(self, item_id: str) -> Dict | None:
        return self.db.get_item(item_id)

    def list_for_blueprint(self, language: str, formats: List[str], avoid_items: List[str]) -> List[Dict]:
        return self.db.list_items(language=language, formats=formats, avoid_items=avoid_items)
