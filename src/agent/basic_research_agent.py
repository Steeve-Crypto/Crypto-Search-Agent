"""
Basic Research Agent Skeleton - Phase 1 End Goal
Uses CrewAI + Ollama (local) + our data tools.
This will be expanded in Phase 2 with better prompts and full tool set.
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from langchain_ollama import ChatOllama

# Import our tools (will be wrapped properly in Phase 2)
from src.data.market_data import get_market_overview
from src.data.dune_tool import DuneOnChainTool
from src.data.defillama_tool import DefiLlamaTool

load_dotenv()

# LLM Config (local Ollama)
llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", "llama3.1:8b"),
    temperature=float(os.getenv("TEMPERATURE", 0.25)),
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
)

# Simple tool wrappers for demo (full Pydantic schemas in Phase 2)
def market_tool(assets: str = "BTC,ETH,SOL"):
    return get_market_overview(assets.split(","))

def onchain_demo():
    dune = DuneOnChainTool()
    if dune.is_available():
        return dune.get_whale_activity()
    return {"note": "Dune not configured - using cached/demo mode"}

# Define the Research Agent
research_agent = Agent(
    role="Chief Intelligence Officer",
    goal="Produce accurate, balanced, source-grounded crypto market briefings using price, news, and on-chain data.",
    backstory="""You are a professional crypto analyst at a trading desk. You never hallucinate numbers. 
    You always cite sources (CoinGecko, Dune, DeFiLlama, etc.). You present both bull and bear cases.
    You highlight risks and on-chain signals that support or contradict price action.""",
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

# Demo Task
demo_task = Task(
    description="""Gather latest market data for BTC, ETH, SOL. 
    Check for recent whale activity or stablecoin flows if possible.
    Produce a short structured briefing with:
    - Current prices & 24h changes
    - Key on-chain observations (if available)
    - One bullish and one bearish factor
    - Overall risk summary
    Keep it concise and factual.""",
    expected_output="Markdown formatted briefing with clear sections and source citations.",
    agent=research_agent,
)

def run_demo_briefing():
    print("🚀 Running basic Research Agent demo (Phase 1)...")
    print("   (This will improve significantly in Phase 2 with proper tools)")
    
    crew = Crew(
        agents=[research_agent],
        tasks=[demo_task],
        process=Process.sequential,
        verbose=True
    )
    
    result = crew.kickoff()
    print("\n" + "="*60)
    print("AGENT OUTPUT (Demo):")
    print("="*60)
    print(result)
    return result

if __name__ == "__main__":
    # Quick sanity check before full run
    print("Testing data access first...")
    print(get_market_overview(["BTC"])[:1])
    
    # Uncomment to run full agent (requires Ollama running + model pulled)
    # run_demo_briefing()
    print("\n✅ Basic agent skeleton ready. Uncomment run_demo_briefing() after Ollama is set up.")
