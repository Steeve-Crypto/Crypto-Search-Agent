"""
DeFiLlama Tool - Completely free, no key, no credits
TVL, yields, stablecoins, protocol data
"""

import requests
from typing import Dict, Any, List
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
import logging

logger = logging.getLogger(__name__)

load_dotenv()

class DefiLlamaTool:
    """Zero-cost DeFi intelligence from public DeFiLlama API."""

    BASE_URL = "https://api.llama.fi"

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, Exception)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    def _get(self, endpoint: str) -> Any:
        try:
            r = requests.get(f"{self.BASE_URL}{endpoint}", timeout=20)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"[DefiLlama] Error on {endpoint}: {e}")
            return None

    def get_all_protocols(self) -> List[Dict[str, Any]]:
        """All protocols with current TVL."""
        data = self._get("/protocols")
        return data if isinstance(data, list) else []

    def get_tvl(self, protocol_slug: str) -> Dict[str, Any]:
        """Current + historical TVL for one protocol."""
        return self._get(f"/tvl/{protocol_slug}") or {}

    def get_yields(self) -> List[Dict[str, Any]]:
        data = self._get("/yields/pools")
        return data.get("data", []) if data else []

    def get_stablecoins(self) -> Dict[str, Any]:
        return self._get("/stablecoins") or {}


if __name__ == "__main__":
    tool = DefiLlamaTool()
    protocols = tool.get_all_protocols()
    print(f"DeFiLlama: {len(protocols)} protocols available")
    if protocols:
        print(f"Example: {protocols[0].get('name')} TVL=${protocols[0].get('tvl', 0):,.0f}")
    
    yields = tool.get_yields()
    print(f"Yields pools: {len(yields)}")
