"""
Market Data Fetchers - Phase 1 Core
CoinGecko (prices, market data) + CCXT (exchange tickers, public mode)
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import requests
import pandas as pd
from pycoingecko import CoinGeckoAPI
import ccxt
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
import logging

load_dotenv()
logger = logging.getLogger(__name__)

load_dotenv()

cg = CoinGeckoAPI()

# Retry decorator for flaky API calls
retry_strategy = retry(
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((requests.exceptions.RequestException, Exception)),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True
)

# Common CoinGecko ID map (extend as needed)
COINGECKO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "AVAX": "avalanche-2",
    "BNB": "binancecoin",
    "XRP": "ripple",
    "DOGE": "dogecoin",
    "ADA": "cardano",
}

def get_coingecko_id(symbol: str) -> str:
    return COINGECKO_IDS.get(symbol.upper(), symbol.lower())

@retry_strategy
def get_market_overview(assets: List[str] = None, vs_currency: str = "usd") -> List[Dict[str, Any]]:
    """
    Get current market data for a list of assets.
    Returns list of dicts with price, 24h change, volume, market cap, etc.
    """
    if assets is None:
        assets = os.getenv("DEFAULT_ASSETS", "BTC,ETH").split(",")
    
    ids = [get_coingecko_id(a) for a in assets]
    try:
        data = cg.get_coins_markets(
            vs_currency=vs_currency,
            ids=ids,
            order="market_cap_desc",
            per_page=50,
            page=1,
            sparkline=False,
            price_change_percentage="24h"
        )
        results = []
        for coin in data:
            results.append({
                "symbol": coin["symbol"].upper(),
                "name": coin["name"],
                "price": coin["current_price"],
                "market_cap": coin.get("market_cap"),
                "volume_24h": coin.get("total_volume"),
                "change_24h": coin.get("price_change_percentage_24h"),
                "last_updated": coin.get("last_updated"),
                "source": "coingecko"
            })
        return results
    except Exception as e:
        print(f"[MarketData] CoinGecko error: {e}")
        return []

@retry_strategy
def get_historical_prices(symbol: str, days: int = 30, vs_currency: str = "usd") -> pd.DataFrame:
    """Get historical daily prices for charting/context."""
    cg_id = get_coingecko_id(symbol)
    try:
        data = cg.get_coin_market_chart_by_id(
            id=cg_id, vs_currency=vs_currency, days=days, interval="daily"
        )
        prices = data.get("prices", [])
        df = pd.DataFrame(prices, columns=["timestamp", "price"])
        df["date"] = pd.to_datetime(df["timestamp"], unit="ms").dt.date
        df = df[["date", "price"]]
        df["symbol"] = symbol.upper()
        return df
    except Exception as e:
        print(f"[MarketData] Historical error for {symbol}: {e}")
        return pd.DataFrame()

@retry_strategy
def get_ccxt_ticker(symbol: str, exchange: str = "binance") -> Optional[Dict[str, Any]]:
    """Public ticker from CCXT (no API key needed for public data)."""
    try:
        ex = getattr(ccxt, exchange)()
        ex.load_markets()
        ticker = ex.fetch_ticker(f"{symbol}/USDT")
        return {
            "symbol": symbol.upper(),
            "exchange": exchange,
            "last": ticker.get("last"),
            "bid": ticker.get("bid"),
            "ask": ticker.get("ask"),
            "volume": ticker.get("baseVolume"),
            "change_24h": ticker.get("percentage"),
            "timestamp": ticker.get("timestamp"),
            "source": f"ccxt_{exchange}"
        }
    except Exception as e:
        print(f"[CCXT] Error fetching {symbol} from {exchange}: {e}")
        return None

if __name__ == "__main__":
    print("=== Testing Market Data Fetchers (Phase 1) ===")
    overview = get_market_overview(["BTC", "ETH", "SOL"])
    print(f"Market Overview: {len(overview)} assets")
    for item in overview:
        print(f"  {item['symbol']}: ${item['price']:,.2f} ({item.get('change_24h', 0):+.2f}%)")
    
    hist = get_historical_prices("BTC", days=7)
    print(f"\nHistorical BTC (last 7 days): {len(hist)} rows")
    
    ticker = get_ccxt_ticker("BTC", "binance")
    if ticker:
        print(f"\nCCXT Binance BTC: last=${ticker['last']}")
