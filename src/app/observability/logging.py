from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from src.app.config import DEBUG_MODE

LOG_PATH = Path(__file__).resolve().parents[2] / 'logs' / 'app.jsonl'


def log_event(event: dict[str, Any]):
    if not DEBUG_MODE:
        return
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, 'a', encoding='utf-8') as fh:
        fh.write(json.dumps({'timestamp': datetime.utcnow().isoformat(), **event}, default=str) + '\n')
