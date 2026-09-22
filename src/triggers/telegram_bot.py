"""
Telegram Trigger for Crypto Research Agent - Phase 2 (+ Phase 1 alert helpers)
Sends daily briefings or responds to commands.
"""

import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from src.agent.research_agent import run_research_briefing
from src.utils.logger import logger  # Use centralized logger

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def _default_watchlist() -> str:
    return os.getenv("WATCHLIST", "FIRO,XLM,ZEC")


def _parse_assets_arg(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Optional /briefing FIRO,XLM args → comma list; else WATCHLIST env."""
    if context.args:
        # Allow: /briefing FIRO XLM ZEC  or  /briefing FIRO,XLM,ZEC
        joined = " ".join(context.args).replace(" ", ",")
        parts = [p.strip().upper() for p in joined.split(",") if p.strip()]
        if parts:
            return ",".join(parts)
    return _default_watchlist()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Crypto Research Agent online.\n"
        "Commands:\n"
        "  /briefing [assets] — research report (LLM)\n"
        "  /watch — show watchlist + alert threshold\n"
        "  /prices — quick price snapshot (no LLM)\n"
    )


async def send_briefing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Trigger research briefing and send via Telegram. Refined error handling."""
    assets = _parse_assets_arg(context)
    await update.message.reply_text(
        f"🔄 Generating briefing for {assets}... "
        "This may take 30-90 seconds depending on data sources."
    )

    try:
        briefing = run_research_briefing(assets=assets)
        # Handle long messages (Telegram limit ~4096 chars)
        if len(briefing) > 4000:
            parts = [briefing[i:i + 3800] for i in range(0, len(briefing), 3800)]
            for i, part in enumerate(parts):
                suffix = f"\n\n--- Part {i + 1}/{len(parts)} ---" if len(parts) > 1 else ""
                await update.message.reply_text(part + suffix, parse_mode="Markdown")
        else:
            await update.message.reply_text(briefing, parse_mode="Markdown")

        logger.info("Briefing successfully sent via Telegram")
    except Exception as e:
        logger.error(f"Telegram send_briefing error: {e}")
        await update.message.reply_text(
            "❌ Sorry, failed to generate or send briefing.\n"
            "Common fixes: Ensure Ollama is running (`ollama serve`), check .env keys, or try again in a minute."
        )


async def watch_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show current WATCHLIST and alert threshold settings."""
    watchlist = _default_watchlist()
    threshold = os.getenv("ALERT_THRESHOLD_PCT", "5")
    poll = os.getenv("ALERT_POLL_SECONDS", "300")
    cooldown = os.getenv("ALERT_COOLDOWN_MINUTES", "60")
    await update.message.reply_text(
        f"👁 Watchlist: {watchlist}\n"
        f"Alert threshold: {threshold}%\n"
        f"Poll interval: {poll}s\n"
        f"Cooldown: {cooldown}m\n\n"
        "Price alerts run via `python run_price_alerts.py` (separate from this bot)."
    )


async def prices_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Quick price snapshot for watchlist — HTTP only, no LLM."""
    assets = _parse_assets_arg(context)
    symbols = [s.strip().upper() for s in assets.split(",") if s.strip()]
    await update.message.reply_text(f"📡 Fetching prices for {', '.join(symbols)}...")
    try:
        from src.alerts.price_fetcher import fetch_prices

        prices = fetch_prices(symbols)
        if not prices:
            await update.message.reply_text("⚠️ No prices available right now.")
            return
        lines = []
        for p in prices:
            chg = p.get("change_24h")
            chg_s = f"{chg:+.2f}%" if chg is not None else "n/a"
            price = p["price"]
            if price >= 100:
                price_s = f"${price:,.2f}"
            elif price >= 1:
                price_s = f"${price:,.4f}"
            else:
                price_s = f"${price:,.6f}"
            lines.append(f"{p['symbol']}: {price_s} ({p['source']}, 24h {chg_s})")
        await update.message.reply_text("💰 Prices\n" + "\n".join(lines))
    except Exception as e:
        logger.error(f"Telegram /prices error: {e}")
        await update.message.reply_text(f"❌ Price fetch failed: {e}")


def run_telegram_bot():
    """Start the Telegram bot with refined startup checks."""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set in .env — Telegram bot disabled.")
        print("⚠️  Set TELEGRAM_BOT_TOKEN in .env to enable Telegram trigger.")
        return

    try:
        app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("briefing", send_briefing))
        app.add_handler(CommandHandler("watch", watch_cmd))
        app.add_handler(CommandHandler("prices", prices_cmd))

        logger.info("Telegram bot initialized successfully")
        print("🚀 Telegram Bot started.")
        print("   /briefing [assets]  /watch  /prices")
        app.run_polling()
    except Exception as e:
        logger.error(f"Failed to start Telegram bot: {e}")
        print(f"❌ Telegram bot failed to start: {e}")


if __name__ == "__main__":
    run_telegram_bot()
