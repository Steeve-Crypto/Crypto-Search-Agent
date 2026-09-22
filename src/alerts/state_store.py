"""
Persistent JSON state for price alerts (last prices + last alert timestamps).
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

from dotenv import load_dotenv

from src.utils.logger import logger

load_dotenv()

DEFAULT_STATE_PATH = "./data/alert_state.json"


def get_state_path() -> str:
    return os.getenv("PRICE_ALERT_STATE_PATH", DEFAULT_STATE_PATH)


def _empty_state() -> Dict[str, Any]:
    return {"assets": {}, "updated_at": None}


def load_state(path: str | None = None) -> Dict[str, Any]:
    """Load alert state from JSON. Returns empty structure if missing/corrupt."""
    path = path or get_state_path()
    if not os.path.exists(path):
        return _empty_state()
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return _empty_state()
        data.setdefault("assets", {})
        return data
    except (json.JSONDecodeError, OSError) as e:
        logger.warning(f"Could not load alert state from {path}: {e}; starting fresh")
        return _empty_state()


def save_state(state: Dict[str, Any], path: str | None = None) -> None:
    """Atomically-ish write state JSON (write temp then replace)."""
    path = path or get_state_path()
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    state = dict(state)
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
    os.replace(tmp_path, path)
    logger.debug(f"Alert state saved to {path}")


def upsert_asset(
    state: Dict[str, Any],
    symbol: str,
    *,
    last_price: float | None = None,
    last_alert_price: float | None = None,
    last_alert_at: str | None = None,
) -> Dict[str, Any]:
    """Update per-asset fields in state (mutates and returns state)."""
    assets = state.setdefault("assets", {})
    entry = assets.setdefault(symbol.upper(), {})
    if last_price is not None:
        entry["last_price"] = last_price
    if last_alert_price is not None:
        entry["last_alert_price"] = last_alert_price
    if last_alert_at is not None:
        entry["last_alert_at"] = last_alert_at
    return state
