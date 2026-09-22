"""
Alert decision engine: threshold + cooldown, message formatting, state updates.
Pure logic — no network I/O.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv

from src.alerts.state_store import upsert_asset

load_dotenv()


def _parse_iso(ts: Optional[str]) -> Optional[datetime]:
    if not ts:
        return None
    try:
        # Support trailing Z
        if ts.endswith("Z"):
            ts = ts[:-1] + "+00:00"
        return datetime.fromisoformat(ts)
    except ValueError:
        return None


def _pct_change(old: float, new: float) -> float:
    if old == 0:
        return 0.0
    return ((new - old) / old) * 100.0


def _fmt_price(price: float) -> str:
    if price >= 100:
        return f"${price:,.2f}"
    if price >= 1:
        return f"${price:,.4f}"
    return f"${price:,.6f}"


def _fmt_pct(pct: Optional[float]) -> str:
    if pct is None:
        return "n/a"
    return f"{pct:+.1f}%"


def format_alert_message(
    symbol: str,
    price: float,
    source: str,
    pct_vs_last: float,
    change_24h: Optional[float],
    threshold: float,
) -> str:
    """Format a concise Telegram-friendly alert line."""
    return (
        f"{symbol} alert: {_fmt_price(price)} on {source} "
        f"({_fmt_pct(pct_vs_last)} vs last check / {_fmt_pct(change_24h)} 24h). "
        f"Threshold {threshold:g}%."
    )


def should_alert(
    symbol: str,
    current_price: float,
    state: Dict[str, Any],
    threshold_pct: float,
    cooldown_minutes: int,
    now: Optional[datetime] = None,
) -> Tuple[bool, Optional[float]]:
    """
    Decide whether to fire an alert for this asset.

    Returns (should_fire, pct_vs_reference).
    Reference price is last_alert_price if present, else last_price (baseline set).
    First observation only seeds state — no alert.
    """
    now = now or datetime.now(timezone.utc)
    entry = (state.get("assets") or {}).get(symbol.upper(), {})
    ref = entry.get("last_alert_price")
    if ref is None:
        ref = entry.get("last_price")

    if ref is None:
        return False, None  # seed only

    pct = _pct_change(float(ref), float(current_price))
    if abs(pct) < threshold_pct:
        return False, pct

    last_alert_at = _parse_iso(entry.get("last_alert_at"))
    if last_alert_at is not None:
        # Normalize to aware UTC
        if last_alert_at.tzinfo is None:
            last_alert_at = last_alert_at.replace(tzinfo=timezone.utc)
        if now - last_alert_at < timedelta(minutes=cooldown_minutes):
            return False, pct

    return True, pct


def evaluate_alerts(
    prices: List[Dict[str, Any]],
    state: Dict[str, Any],
    threshold_pct: Optional[float] = None,
    cooldown_minutes: Optional[int] = None,
    now: Optional[datetime] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Given current prices + persisted state, return (alerts, updated_state).

    Each alert dict: {symbol, price, source, change_24h, pct_vs_last, message}
    Always updates last_price for every fetched asset. On alert, also updates
    last_alert_price / last_alert_at.
    """
    threshold_pct = float(
        threshold_pct if threshold_pct is not None else os.getenv("ALERT_THRESHOLD_PCT", "5")
    )
    cooldown_minutes = int(
        cooldown_minutes
        if cooldown_minutes is not None
        else os.getenv("ALERT_COOLDOWN_MINUTES", "60")
    )
    now = now or datetime.now(timezone.utc)
    now_iso = now.isoformat()

    alerts: List[Dict[str, Any]] = []

    for item in prices:
        symbol = str(item["symbol"]).upper()
        price = float(item["price"])
        source = item.get("source") or "unknown"
        change_24h = item.get("change_24h")
        if change_24h is not None:
            change_24h = float(change_24h)

        fire, pct = should_alert(
            symbol, price, state, threshold_pct, cooldown_minutes, now=now
        )

        # Always refresh last_price so next cycle has a baseline
        upsert_asset(state, symbol, last_price=price)

        if fire and pct is not None:
            msg = format_alert_message(
                symbol, price, source, pct, change_24h, threshold_pct
            )
            alerts.append(
                {
                    "symbol": symbol,
                    "price": price,
                    "source": source,
                    "change_24h": change_24h,
                    "pct_vs_last": pct,
                    "message": msg,
                }
            )
            upsert_asset(
                state,
                symbol,
                last_alert_price=price,
                last_alert_at=now_iso,
            )

    return alerts, state
