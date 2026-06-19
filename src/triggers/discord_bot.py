"""
Discord Bot Trigger for Crypto Research Agent - Phase 2/3
Interactive !briefing or /briefing command.
Uses discord.py. For scheduled reports, prefer Discord Webhook (see scheduler).
"""
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from src.agent.research_agent import run_research_briefing
from src.utils.logger import logger

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True  # Required for reading message content

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    logger.info(f"Discord bot logged in as {bot.user} (ID: {bot.user.id})")
    print(f"🚀 Discord Bot ready. Use !briefing in any channel the bot can see.")


@bot.command(name="briefing", aliases=["report", "crypto"])
async def send_briefing(ctx: commands.Context):
    """Generate and send crypto research briefing via Discord."""
    await ctx.send("🔄 Generating briefing... This may take 30-90 seconds. Please wait.")
    
    try:
        briefing = run_research_briefing(assets="BTC,ETH,SOL")
        
        # Discord message limit ~2000 chars. Split if needed.
        if len(briefing) > 1900:
            parts = [briefing[i:i+1800] for i in range(0, len(briefing), 1800)]
            for i, part in enumerate(parts[:3]):  # Max 3 parts to avoid spam
                suffix = f"\n\n--- Part {i+1}/{min(len(parts), 3)} ---" if len(parts) > 1 else ""
                await ctx.send(part + suffix)
            if len(parts) > 3:
                await ctx.send("⚠️ Report is very long — full version available in dashboard or logs.")
        else:
            await ctx.send(briefing)
        
        logger.info(f"Briefing sent via Discord to {ctx.author}")
    except Exception as e:
        logger.error(f"Discord briefing error: {e}")
        await ctx.send(
            "❌ Failed to generate briefing.\n"
            "Tips: Make sure Ollama is running, check API keys in .env, and try again shortly."
        )


@bot.event
async def on_command_error(ctx: commands.Context, error):
    """Global error handler for commands."""
    if isinstance(error, commands.CommandNotFound):
        return  # Ignore unknown commands
    logger.error(f"Discord command error in {ctx.command}: {error}")
    await ctx.send("⚠️ An error occurred while processing your command. Please try again.")


def run_discord_bot():
    """Start the Discord bot."""
    if not DISCORD_BOT_TOKEN:
        logger.warning("DISCORD_BOT_TOKEN not set in .env — Discord bot disabled.")
        print("⚠️  Set DISCORD_BOT_TOKEN in .env to enable Discord interactive trigger.")
        return
    
    try:
        logger.info("Starting Discord bot...")
        bot.run(DISCORD_BOT_TOKEN)
    except Exception as e:
        logger.error(f"Discord bot failed to start: {e}")
        print(f"❌ Discord bot error: {e}. Check your token and internet connection.")


if __name__ == "__main__":
    run_discord_bot()