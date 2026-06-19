"""
Quick runner for the Research Agent + Telegram integration.
"""
from src.agent.research_agent import run_research_briefing
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    print("🚀 Running Crypto Research Briefing...")
    briefing = run_research_briefing()
    print("\n" + "="*80)
    print(briefing)
    print("="*80)
    print("✅ Briefing complete. Ready for Telegram scheduling or dashboard.")
