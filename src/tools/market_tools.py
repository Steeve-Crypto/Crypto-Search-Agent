"""
LLM-callable Tools for Phase 2 - Market + On-Chain Data
Wrapped for CrewAI / LangChain agent tool calling.
"""

from typing import List, Dict, Any, Optional
from src.data.market_data import get_market_overview, get_historical_prices, get_ccxt_ticker
from src.data.dune_tool import DuneOnChainTool
from src.data.defillama_tool import DefiLlamaTool
from src.data.chainlink_tool import ChainlinkPriceTool
import json

dune_tool = DuneOnChainTool()
defi_tool = DefiLlamaTool()

def get_current_market_data(assets: Optional[List[str]] = None) -> str:
    """Fetch latest prices and market stats for given assets."""
    if not assets:
        assets = ["BTC", "ETH", "SOL"]
    data = get_market_overview(assets)
    return json.dumps(data, default=str, indent=2)

def get_price_history(symbol: str, days: int = 7) -> str:
    """Get historical price data for technical context."""
    df = get_historical_prices(symbol, days=days)
    if df.empty:
        return "No historical data available."
    return df.to_json(orient="records")

def get_exchange_ticker(symbol: str, exchange: str = "binance") -> str:
    """Get real-time ticker from exchange."""
    ticker = get_ccxt_ticker(symbol, exchange)
    return json.dumps(ticker, default=str) if ticker else "Ticker unavailable."

def get_onchain_whale_activity(hours: int = 24) -> str:
    """On-chain whale movements via Dune."""
    result = dune_tool.get_whale_activity(hours)
    return json.dumps(result, default=str)

def get_defillama_yields() -> str:
    """Current high-yield opportunities."""
    yields = defi_tool.get_yields()
    # Top 10
    top_yields = sorted(yields, key=lambda x: x.get("apy", 0), reverse=True)[:10]
    return json.dumps(top_yields, default=str)

def get_defillama_tvl_summary() -> str:
    """Top protocols by TVL."""
    protocols = defi_tool.get_all_protocols()[:15]
    summary = [{"name": p.get("name"), "tvl": p.get("tvl"), "chain": p.get("chain")} for p in protocols]
    return json.dumps(summary, default=str)


def get_crypto_news(limit: int = 10) -> str:
    """Fetch latest crypto news headlines (using free public endpoints or CoinGecko)."""
    try:
        # CoinGecko news endpoint (free)
        import requests
        response = requests.get("https://api.coingecko.com/api/v3/news", timeout=10)
        if response.ok:
            news = response.json().get("data", [])[:limit]
            return json.dumps([{"title": n.get("title"), "description": n.get("description")[:200], "url": n.get("url")} for n in news], default=str)
        else:
            return "News API unavailable."
    except Exception as e:
        return f"News fetch error: {str(e)}"


def get_fear_and_greed_index() -> str:
    """Alternative Fear & Greed Index (free public sources)."""
    try:
        import requests
        # Alternative free endpoint (e.g. alternative.me or similar)
        response = requests.get("https://api.alternative.me/fng/", timeout=10)
        if response.ok:
            data = response.json().get("data", [{}])[0]
            return json.dumps({
                "value": data.get("value"),
                "value_classification": data.get("value_classification"),
                "timestamp": data.get("timestamp")
            })
        return "Fear & Greed data unavailable."
    except Exception as e:
        return f"Fear & Greed fetch error: {str(e)}"


# Chainlink decentralized oracle tool (new in v1.5)
chainlink_tool = ChainlinkPriceTool()

def get_chainlink_price(symbol: str = "ETH") -> str:
    """
    Get trusted, decentralized price from Chainlink Price Feeds (on-chain oracle).
    Excellent for cross-verification against CoinGecko / exchange data.
    """
    data = chainlink_tool.get_latest_price(symbol)
    return json.dumps(data, default=str, indent=2)
