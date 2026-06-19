"""
Chainlink Price Feeds Tool - Decentralized, on-chain oracle data (free to read)
Integrates trusted, manipulation-resistant prices into the Crypto Research Agent.
"""

import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
from web3 import Web3
import logging

logger = logging.getLogger(__name__)
load_dotenv()


class ChainlinkPriceTool:
    """
    Zero-cost access to Chainlink decentralized price oracles on Ethereum.
    Provides high-trust prices for major assets (BTC, ETH, SOL, etc.).
    Perfect for cross-verification against centralized sources like CoinGecko.
    """

    # Reliable free public RPC (Ankr free tier - sufficient for agent use)
    DEFAULT_RPC = "https://rpc.ankr.com/eth"

    # Major Chainlink Price Feed Proxy addresses (Ethereum Mainnet)
    # Source: https://docs.chain.link/data-feeds/price-feeds/addresses (verified June 2026)
    # All reads are free (view calls only). No gas or LINK tokens required.
    FEEDS = {
        "BTC": "0xF4030086522a5bEEa4988F8cA5B36dbC97BeE88c",   # BTC / USD
        "ETH": "0x5f4ec3df9cbd43714fe2740f5e3616155c5b8419",   # ETH / USD
        "SOL": "0x4ffC43a60e009B551865A93d232E33Fce9f01507",   # SOL / USD
        "LINK": "0x2c1d072e956AFFC0D435Cb7AC38EF18d24d9127c",  # LINK / USD - Chainlink token itself
        # AVAX/USD primarily lives on Avalanche C-Chain (address: 0x0A77230d17318075983913bC2145DB16C7366156)
        # To add AVAX support: Change RPC to Avalanche (e.g. https://rpc.ankr.com/avalanche) and uncomment below.
        # "AVAX": "0x0A77230d17318075983913bC2145DB16C7366156",
    }

    # Minimal AggregatorV3Interface ABI (latestRoundData + helpers)
    ABI = '[{"inputs":[],"name":"decimals","outputs":[{"internalType":"uint8","name":"","type":"uint8"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"description","outputs":[{"internalType":"string","name":"","type":"string"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"latestRoundData","outputs":[{"internalType":"uint80","name":"roundId","type":"uint80"},{"internalType":"int256","name":"answer","type":"int256"},{"internalType":"uint256","name":"startedAt","type":"uint256"},{"internalType":"uint256","name":"updatedAt","type":"uint256"},{"internalType":"uint80","name":"answeredInRound","type":"uint80"}],"stateMutability":"view","type":"function"}]'

    def __init__(self):
        rpc_url = os.getenv("CHAINLINK_RPC_URL", self.DEFAULT_RPC)
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 20}))
        self.cache: Dict[str, tuple] = {}
        self.cache_ttl_seconds = 90
        self.supported_symbols = list(self.FEEDS.keys())

    def _is_connected(self) -> bool:
        try:
            return self.w3.is_connected()
        except Exception:
            return False

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1.5, min=2, max=12),
        retry=retry_if_exception_type(Exception),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    def _fetch_latest_round(self, feed_address: str) -> tuple:
        """Internal method with retry logic for fetching on-chain data."""
        if not self._is_connected():
            raise ConnectionError("Cannot connect to Ethereum RPC for Chainlink")

        checksum_address = Web3.to_checksum_address(feed_address)
        contract = self.w3.eth.contract(address=checksum_address, abi=self.ABI)
        return contract.functions.latestRoundData().call()

    def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """
        Get the latest price from Chainlink oracle for a supported symbol.
        Returns rich context including round info and source.
        """
        symbol = symbol.upper().strip().replace("/USD", "").replace("USD", "")
        if symbol not in self.FEEDS:
            return {
                "error": f"Unsupported symbol '{symbol}'. Supported: {', '.join(self.supported_symbols)}",
                "supported_symbols": self.supported_symbols
            }

        # Check cache
        now = datetime.utcnow()
        if symbol in self.cache:
            cached_time, cached_data = self.cache[symbol]
            if (now - cached_time).total_seconds() < self.cache_ttl_seconds:
                cached_data = cached_data.copy()
                cached_data["cached"] = True
                return cached_data

        try:
            feed_address = self.FEEDS[symbol]
            round_data = self._fetch_latest_round(feed_address)

            decimals = 8  # Standard for most USD feeds
            raw_price = round_data[1]
            price = float(raw_price) / (10 ** decimals)

            updated_at = datetime.fromtimestamp(round_data[3]).isoformat() + "Z"

            result = {
                "symbol": f"{symbol}/USD",
                "price_usd": round(price, 2),
                "updated_at": updated_at,
                "round_id": str(round_data[0]),
                "answered_in_round": str(round_data[4]),
                "source": "Chainlink Decentralized Oracle Network (Ethereum Mainnet)",
                "note": "Manipulation-resistant price aggregated from 20+ independent oracles. Use for cross-verification with CoinGecko/exchanges.",
                "cached": False,
                "decimals_used": decimals
            }

            self.cache[symbol] = (now, result.copy())
            return result

        except Exception as e:
            logger.error(f"Chainlink fetch failed for {symbol}: {e}")
            return {
                "error": f"Failed to fetch Chainlink price for {symbol}: {str(e)}",
                "symbol": f"{symbol}/USD",
                "source": "Chainlink"
            }

    def get_supported_symbols(self) -> list[str]:
        return self.supported_symbols


if __name__ == "__main__":
    tool = ChainlinkPriceTool()
    print("ChainlinkPriceTool ready. Supported symbols:", tool.get_supported_symbols())
    for sym in ["ETH", "BTC", "SOL", "LINK"]:
        data = tool.get_latest_price(sym)
        if "price_usd" in data:
            print(f"{sym}/USD: ${data['price_usd']:,.2f} (updated {data['updated_at']})")
        else:
            print(f"{sym}: {data}")
