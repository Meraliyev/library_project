from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from storage.postgres import PostgresStore


@dataclass
class FeedbackEvent:
    exposure_id: str
    item_id: str
    action: str
    meta: Dict[str, Any]


class FeedbackProcessor:
    def __init__(self, pg: PostgresStore):
        self.pg = pg

    def record(self, event: FeedbackEvent) -> None:
        self.pg.insert_feedback(
            exposure_id=event.exposure_id,
            item_id=event.item_id,
            action=event.action,
            meta=event.meta,
        )
