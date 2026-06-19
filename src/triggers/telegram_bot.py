"""
Telegram Trigger for Crypto Research Agent - Phase 2
Sends daily briefings or responds to commands.
"""

import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from src.agent.research_agent import run_research_briefing
from src.utils.logger import logger  # Use centralized logger

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Crypto Research Agent online.\nUse /briefing for latest report.")

async def send_briefing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Trigger research briefing and send via Telegram. Refined error handling."""
    await update.message.reply_text("🔄 Generating briefing... This may take 30-90 seconds depending on data sources.")
    
    try:
        briefing = run_research_briefing(assets="BTC,ETH,SOL")
        # Handle long messages (Telegram limit ~4096 chars)
        if len(briefing) > 4000:
            parts = [briefing[i:i+3800] for i in range(0, len(briefing), 3800)]
            for i, part in enumerate(parts):
                suffix = f"\n\n--- Part {i+1}/{len(parts)} ---" if len(parts) > 1 else ""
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
        
        logger.info("Telegram bot initialized successfully")
        print("🚀 Telegram Bot started. Send /briefing to your bot to get a research report.")
        app.run_polling()
    except Exception as e:
        logger.error(f"Failed to start Telegram bot: {e}")
        print(f"❌ Telegram bot failed to start: {e}")

if __name__ == "__main__":
    run_telegram_bot()
