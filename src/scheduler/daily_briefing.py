"""
Daily Briefing Scheduler - Designed to be run via cron (or GitHub Actions, etc.)
Generates research report using the agent and pushes to Telegram + Discord Webhook.
This is lightweight and does NOT require the interactive bots to be running.

Cron example (every day at 08:00):
0 8 * * * cd /home/workdir/artifacts/crypto_research_agent && /path/to/.venv/bin/python -m src.scheduler.daily_briefing >> logs/cron.log 2>&1

Or for testing: python -m src.scheduler.daily_briefing
"""
import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
from src.agent.research_agent import run_research_briefing
from src.utils.logger import logger

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
WATCHLIST = os.getenv("WATCHLIST", "BTC,ETH,SOL")


def send_to_telegram(text: str) -> bool:
    """Send message via Telegram Bot API (direct, no library needed)."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.info("Telegram credentials not set — skipping Telegram delivery.")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    # Split long messages
    max_len = 4000
    parts = [text[i:i+max_len] for i in range(0, len(text), max_len)] if len(text) > max_len else [text]
    
    success = True
    for i, part in enumerate(parts):
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": part + (f"\n\n[Part {i+1}/{len(parts)}]" if len(parts) > 1 else ""),
            "parse_mode": "Markdown",
            "disable_web_page_preview": True
        }
        try:
            resp = requests.post(url, json=payload, timeout=30)
            if resp.status_code != 200:
                logger.error(f"Telegram API error: {resp.text}")
                success = False
        except Exception as e:
            logger.error(f"Failed to send to Telegram: {e}")
            success = False
    return success


def send_to_discord_webhook(text: str) -> bool:
    """Send via Discord Webhook (great for scheduled reports, no bot needed)."""
    if not DISCORD_WEBHOOK_URL:
        logger.info("DISCORD_WEBHOOK_URL not set — skipping Discord delivery.")
        return False
    
    # Discord has ~2000 char limit per message. Use embeds for better formatting or split.
    max_len = 1900
    parts = [text[i:i+max_len] for i in range(0, len(text), max_len)] if len(text) > max_len else [text]
    
    success = True
    for i, part in enumerate(parts[:5]):  # Safety limit
        embed = {
            "title": f"📊 Crypto Research Briefing — {datetime.now().strftime('%Y-%m-%d')}" + (f" (Part {i+1})" if len(parts) > 1 else ""),
            "description": part,
            "color": 0x00ff9f,  # Nice green
            "footer": {"text": "Crypto Research Agent • Free on-chain + market intelligence"}
        }
        payload = {"embeds": [embed]}
        
        try:
            resp = requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=30)
            if resp.status_code not in (200, 204):
                logger.error(f"Discord webhook error: {resp.status_code} {resp.text}")
                success = False
        except Exception as e:
            logger.error(f"Failed to send Discord webhook: {e}")
            success = False
    return success


def main():
    """Main entrypoint for scheduled daily briefing."""
    logger.info("=== Starting scheduled daily crypto research briefing ===")
    
    try:
        briefing = run_research_briefing(assets=WATCHLIST)
        
        # Deliver
        tg_ok = send_to_telegram(briefing)
        dc_ok = send_to_discord_webhook(briefing)
        
        if tg_ok or dc_ok:
            logger.info("Scheduled briefing delivered successfully to at least one channel.")
        else:
            logger.warning("Briefing generated but no delivery channels were configured or successful.")
            # Fallback: print to stdout (visible in cron logs)
            print("\n" + "="*60)
            print(briefing)
            print("="*60 + "\n")
        
        logger.info("=== Scheduled briefing run completed ===")
        return 0
    except Exception as e:
        logger.error(f"Scheduled briefing failed: {e}")
        return 1


if __name__ == "__main__":
    exit(main())