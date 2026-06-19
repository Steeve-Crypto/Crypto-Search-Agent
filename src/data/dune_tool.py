"""
Dune Analytics On-Chain Tool - Phase 1 Integration
Free tier compatible. Prefers cached results to minimize credits.
"""

import os
from typing import Optional, List, Dict, Any
from dune_client.client import DuneClient
from dune_client.types import QueryParameter
from dune_client.query import QueryBase
import pandas as pd
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
import logging

load_dotenv()
logger = logging.getLogger(__name__)

load_dotenv()

class DuneOnChainTool:
    """On-chain intelligence via Dune free tier (2,500 credits/month)."""

    def __init__(self):
        api_key = os.getenv("DUNE_API_KEY")
        if not api_key:
            print("[Dune] WARNING: DUNE_API_KEY not set. On-chain tools will be limited.")
            self.dune = None
        else:
            self.dune = DuneClient(api_key=api_key)

    def is_available(self) -> bool:
        return self.dune is not None

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    def run_query(self, query_id: int, params: Optional[List[QueryParameter]] = None,
                  max_age_hours: int = 6) -> Optional[Dict[str, Any]]:
        """Prefer cached result. Execute only if data is stale."""
        if not self.is_available():
            return {"error": "Dune API key not configured", "cached": True}
        
        try:
            if params:
                query = QueryBase(query_id=query_id, params=params)
                result = self.dune.run_query(query)
            else:
                result = self.dune.get_latest_result(query_id, max_age_hours=max_age_hours)
            return result
        except Exception as e:
            print(f"[Dune] Query {query_id} error: {e}")
            return {"error": str(e)}

    def get_whale_activity(self, hours: int = 24) -> Dict[str, Any]:
        """Large ETH / stablecoin whale transfers. 
        Recommended: Search Dune for 'whale transfers ethereum' or fork popular dashboards.
        Example public query (replace with better one): https://dune.com/michy_ox/eth-whale-transfers-tracker
        """
        # TODO: Replace with a high-quality public query_id from dune.com/explore
        # Good starting points: Search "whale" or "large transfers" on Dune
        WHALE_QUERY_ID = int(os.getenv("DUNE_WHALE_QUERY_ID", "2972"))  # Placeholder - update with real popular ID
        return self.run_query(query_id=WHALE_QUERY_ID, max_age_hours=6)

    def get_stablecoin_flows(self, hours: int = 24) -> Dict[str, Any]:
        """Stablecoin mint/burn, exchange flows, cross-chain movement.
        Good public example: https://dune.com/queries/5748360 (SEA local stablecoin) or 6826007 (Whale concentration)
        """
        STABLE_QUERY_ID = int(os.getenv("DUNE_STABLE_QUERY_ID", "5748360"))
        return self.run_query(query_id=STABLE_QUERY_ID, max_age_hours=6)

    def get_dex_volume(self) -> Dict[str, Any]:
        """DEX trading volume and activity across chains.
        Example: https://dune.com/queries/6562515 (Base Stablecoin DEX Volume)
        """
        DEX_QUERY_ID = int(os.getenv("DUNE_DEX_QUERY_ID", "6562515"))
        return self.run_query(query_id=DEX_QUERY_ID, max_age_hours=12)


if __name__ == "__main__":
    tool = DuneOnChainTool()
    print(f"Dune available: {tool.is_available()}")
    if tool.is_available():
        print("Testing whale activity (cached)...")
        result = tool.get_whale_activity()
        print(f"Result keys: {list(result.keys()) if isinstance(result, dict) else 'N/A'}")
