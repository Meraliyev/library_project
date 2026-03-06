from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List

from storage.postgres import PostgresStore


class ExposureLogger:
    def __init__(self, pg: PostgresStore):
        self.pg = pg

    def log(self, context: Dict[str, Any], items: List[Dict[str, Any]], propensity: float) -> str:
        exposure_id = f"E-{time.strftime('%Y%m')}-{uuid.uuid4().hex[:10]}"
        self.pg.insert_exposure(exposure_id=exposure_id, context=context, items=items, propensity=float(propensity))
        return exposure_id
