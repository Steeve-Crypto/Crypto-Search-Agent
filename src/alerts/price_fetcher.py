"""
USD price fetcher for alert watchlist (FIRO / XLM / ZEC).

Prefer Kraken public ticker for XLM and ZEC; CoinGecko for FIRO.
Falls back to CoinGecko when Kraken is unavailable. Pure HTTP + tenacity — no Ollama.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from src.utils.logger import logger

load_dotenv()

COINGECKO_IDS = {
    "FIRO": "firo",
    "XLM": "stellar",
    "ZEC": "zcash",
}

# Default Kraken pairs (override via KRAKEN_PAIRS=XLM:XXLMZUSD,ZEC:XZECZUSD)
DEFAULT_KRAKEN_PAIRS = {
    "XLM": "XXLMZUSD",
    "ZEC": "XZECZUSD",
}

KRAKEN_TICKER_URL = "https://api.kraken.com/0/public/Ticker"
COINGECKO_SIMPLE_URL = "https://api.coingecko.com/api/v3/simple/price"

retry_strategy = retry(
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((requests.exceptions.RequestException,)),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)


def _parse_kraken_pairs_env() -> Dict[str, str]:
    """Parse optional KRAKEN_PAIRS=XLM:XXLMZUSD,ZEC:XZECZUSD into a map."""
    raw = os.getenv("KRAKEN_PAIRS", "").strip()
    if not raw:
        return dict(DEFAULT_KRAKEN_PAIRS)
    pairs: Dict[str, str] = dict(DEFAULT_KRAKEN_PAIRS)
    for part in raw.split(","):
        part = part.strip()
        if ":" in part:
            sym, pair = part.split(":", 1)
            pairs[sym.strip().upper()] = pair.strip()
    return pairs


@retry_strategy
def _http_get_json(url: str, params: Optional[Dict[str, Any]] = None, timeout: int = 15) -> Dict[str, Any]:
    resp = requests.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def fetch_kraken_ticker(symbol: str) -> Optional[Dict[str, Any]]:
    """Fetch last USD price (+ optional 24h change) from Kraken public Ticker."""
    pairs = _parse_kraken_pairs_env()
    pair = pairs.get(symbol.upper())
    if not pair:
        return None
    try:
        data = _http_get_json(KRAKEN_TICKER_URL, params={"pair": pair})
        if data.get("error"):
            logger.warning(f"Kraken error for {symbol}/{pair}: {data['error']}")
            return None
        result = data.get("result") or {}
        # Kraken may return the pair under a slightly different key
        ticker = result.get(pair) or (next(iter(result.values())) if result else None)
        if not ticker:
            return None
        last = float(ticker["c"][0])  # last trade closed price
        open_price = float(ticker["o"]) if ticker.get("o") else None
        change_24h = None
        if open_price and open_price > 0:
            change_24h = ((last - open_price) / open_price) * 100.0
        return {
            "symbol": symbol.upper(),
            "price": last,
            "source": "kraken",
            "change_24h": change_24h,
            "pair": pair,
        }
    except Exception as e:
        logger.warning(f"Kraken fetch failed for {symbol}: {e}")
        return None


def fetch_coingecko_prices(symbols: List[str]) -> Dict[str, Dict[str, Any]]:
    """Batch-fetch USD prices + 24h change from CoinGecko simple/price."""
    ids = []
    id_to_symbol: Dict[str, str] = {}
    for sym in symbols:
        cg_id = COINGECKO_IDS.get(sym.upper())
        if cg_id:
            ids.append(cg_id)
            id_to_symbol[cg_id] = sym.upper()
    if not ids:
        return {}
    try:
        data = _http_get_json(
            COINGECKO_SIMPLE_URL,
            params={
                "ids": ",".join(ids),
                "vs_currencies": "usd",
                "include_24hr_change": "true",
            },
        )
        out: Dict[str, Dict[str, Any]] = {}
        for cg_id, payload in data.items():
            sym = id_to_symbol.get(cg_id)
            if not sym or "usd" not in payload:
                continue
            out[sym] = {
                "symbol": sym,
                "price": float(payload["usd"]),
                "source": "coingecko",
                "change_24h": payload.get("usd_24h_change"),
            }
        return out
    except Exception as e:
        logger.warning(f"CoinGecko batch fetch failed: {e}")
        return {}


def fetch_prices(symbols: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Fetch current USD prices for the watchlist.

    Preference:
      - XLM / ZEC → Kraken public ticker, CoinGecko fallback
      - FIRO → CoinGecko (id: firo)
    """
    if symbols is None:
        raw = os.getenv("WATCHLIST", "FIRO,XLM,ZEC")
        symbols = [s.strip().upper() for s in raw.split(",") if s.strip()]

    symbols = [s.upper() for s in symbols]
    results: List[Dict[str, Any]] = []
    need_coingecko: List[str] = []

    for sym in symbols:
        if sym in ("XLM", "ZEC"):
            ticker = fetch_kraken_ticker(sym)
            if ticker and ticker.get("price") is not None:
                results.append(ticker)
            else:
                need_coingecko.append(sym)
        else:
            # FIRO and any other symbols → CoinGecko
            need_coingecko.append(sym)

    if need_coingecko:
        cg = fetch_coingecko_prices(need_coingecko)
        for sym in need_coingecko:
            if sym in cg:
                results.append(cg[sym])
            else:
                logger.error(f"No price available for {sym}")

    return results


if __name__ == "__main__":
    print("=== Price fetcher smoke test ===")
    for item in fetch_prices():
        chg = item.get("change_24h")
        chg_s = f"{chg:+.2f}%" if chg is not None else "n/a"
        print(f"  {item['symbol']}: ${item['price']} via {item['source']} (24h {chg_s})")
