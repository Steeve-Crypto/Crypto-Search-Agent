"""
Lightweight Telegram Bot API sender (HTTP only).
Does NOT import python-telegram-bot or the polling app.
"""

from __future__ import annotations

import os
from typing import Optional

import requests
from dotenv import load_dotenv

from src.utils.logger import logger

load_dotenv()

TELEGRAM_API = "https://api.telegram.org"


def send_telegram_message(
    text: str,
    *,
    bot_token: Optional[str] = None,
    chat_id: Optional[str] = None,
    timeout: int = 15,
) -> bool:
    """
    Send a plain-text message via Telegram Bot API.
    Returns True on success, False otherwise.
    """
    bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not bot_token or not chat_id:
        logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing — cannot send alert")
        return False

    url = f"{TELEGRAM_API}/bot{bot_token}/sendMessage"
    try:
        resp = requests.post(
            url,
            json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True},
            timeout=timeout,
        )
        if resp.ok:
            logger.info("Telegram alert sent successfully")
            return True
        logger.error(f"Telegram API error {resp.status_code}: {resp.text[:300]}")
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"Telegram send failed: {e}")
        return False
