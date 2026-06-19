"""
Phase 2: Core Research Agent using CrewAI + Ollama
"""

import os
from crewai import Agent, Task, Crew
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
from src.tools.market_tools import (
    get_current_market_data, get_price_history, get_exchange_ticker,
    get_onchain_whale_activity, get_defillama_yields, get_defillama_tvl_summary,
    get_chainlink_price
)
from src.utils.logger import logger
import traceback

load_dotenv()

# LLM Setup
llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", "llama3.1:8b"),
    temperature=float(os.getenv("TEMPERATURE", 0.25)),
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
)

# Define Tools for the Agent
tools = [
    get_current_market_data,
    get_price_history,
    get_exchange_ticker,
    get_onchain_whale_activity,
    get_defillama_yields,
    get_defillama_tvl_summary,
    get_chainlink_price,          # New: Decentralized on-chain oracle prices
]

research_agent = Agent(
    role="Senior Crypto Research Analyst",
    goal="Provide accurate, balanced, actionable daily crypto market intelligence using multiple data sources.",
    backstory="""You are the lead intelligence officer for a professional crypto trading desk.
    You combine price action, on-chain signals, DeFi metrics, and market sentiment into clear briefings.
    Always be objective, cite sources, highlight risks, and avoid hype.""",
    tools=tools,
    llm=llm,
    verbose=True,
    allow_delegation=False,
    max_iter=15
)

def run_research_briefing(assets: str = "BTC,ETH,SOL", include_onchain: bool = True) -> str:
    """Run the full research briefing task. Returns Markdown string or error message."""
    try:
        task = Task(
            description=f"""
            Generate a professional daily crypto briefing for assets: {assets}.
            
            1. Fetch current market data (prices, changes, volumes) — prefer Chainlink oracle for high-trust prices when possible, then cross-reference with CoinGecko/exchange data
            2. Check on-chain signals via Dune (whales, stablecoin flows if available)
            3. Include relevant DeFi yield and TVL insights from DeFiLlama
            4. Provide balanced, objective analysis: key risks, opportunities, and neutral summary
            5. Structure output with clear sections: Market Snapshot, On-Chain Signals, DeFi Insights, Outlook & Risks.
            
            IMPORTANT: Always include this exact disclaimer at the end:
            "⚠️ DISCLAIMER: This is AI-generated research for informational and educational purposes only. It is NOT financial, investment, or trading advice. Cryptocurrency markets are extremely volatile and risky. Past performance does not predict future results. Always do your own research (DYOR) and consult licensed financial advisors before making any investment decisions. The creators of this tool are not responsible for any financial losses."

            Be concise but insightful. Cite data sources. Never promise returns or give buy/sell recommendations.
            """,
            agent=research_agent,
            expected_output="A well-formatted Markdown briefing with clear sections, data-backed insights, and disclaimer."
        )

        crew = Crew(
            agents=[research_agent],
            tasks=[task],
            verbose=1  # Reduced verbosity for cleaner logs
        )

        logger.info(f"Starting research briefing for: {assets}")
        result = crew.kickoff()
        logger.info("Research briefing completed successfully")
        return str(result)
    except Exception as e:
        error_msg = f"❌ Error generating briefing: {str(e)}\n\nPlease check Ollama is running and API keys are set. Partial data may still be available in logs."
        logger.error(f"Briefing generation failed: {e}\n{traceback.format_exc()}")
        return error_msg