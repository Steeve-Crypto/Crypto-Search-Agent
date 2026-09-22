"""
Price alert runner: fetch → evaluate → notify → sleep.
Supports continuous loop and --once for cron/systemd.
"""

from __future__ import annotations

import os
import time
from typing import List, Optional

from dotenv import load_dotenv

from src.alerts.alert_engine import evaluate_alerts
from src.alerts.price_fetcher import fetch_prices
from src.alerts.state_store import load_state, save_state
from src.alerts.telegram_notify import send_telegram_message
from src.utils.logger import logger

load_dotenv()


def _watchlist() -> List[str]:
    raw = os.getenv("WATCHLIST", "FIRO,XLM,ZEC")
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


def run_once(symbols: Optional[List[str]] = None, dry_run: bool = False) -> List[dict]:
    """
    Single poll cycle. Returns list of alert dicts that were (or would be) sent.
    """
    symbols = symbols or _watchlist()
    logger.info(f"Price alert poll for: {', '.join(symbols)}")

    prices = fetch_prices(symbols)
    if not prices:
        logger.warning("No prices fetched — skipping evaluation")
        return []

    for p in prices:
        chg = p.get("change_24h")
        chg_s = f"{chg:+.2f}%" if chg is not None else "n/a"
        logger.info(f"  {p['symbol']}: ${p['price']} ({p['source']}, 24h {chg_s})")

    state = load_state()
    threshold = float(os.getenv("ALERT_THRESHOLD_PCT", "5"))
    cooldown = int(os.getenv("ALERT_COOLDOWN_MINUTES", "60"))

    alerts, state = evaluate_alerts(
        prices, state, threshold_pct=threshold, cooldown_minutes=cooldown
    )
    save_state(state)

    if not alerts:
        logger.info("No alerts triggered this cycle")
        return []

    for alert in alerts:
        msg = alert["message"]
        logger.info(f"ALERT: {msg}")
        if dry_run:
            logger.info("[dry-run] Skipping Telegram send")
        else:
            ok = send_telegram_message(msg)
            if not ok:
                logger.error(f"Failed to notify for {alert['symbol']}")

    return alerts


def run_loop(symbols: Optional[List[str]] = None, dry_run: bool = False) -> None:
    """Continuous polling loop. Ctrl+C to stop."""
    poll = int(os.getenv("ALERT_POLL_SECONDS", "300"))
    logger.info(
        f"Starting price alert loop (poll={poll}s, "
        f"threshold={os.getenv('ALERT_THRESHOLD_PCT', '5')}%, "
        f"cooldown={os.getenv('ALERT_COOLDOWN_MINUTES', '60')}m)"
    )
    while True:
        try:
            run_once(symbols=symbols, dry_run=dry_run)
        except Exception as e:
            logger.exception(f"Alert cycle error: {e}")
        time.sleep(poll)
