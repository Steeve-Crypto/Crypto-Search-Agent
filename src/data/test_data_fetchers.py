"""
Phase 1 Test Script - Verify all core data fetchers work
Run: python src/data/test_data_fetchers.py
"""

from market_data import get_market_overview, get_historical_prices, get_ccxt_ticker
from dune_tool import DuneOnChainTool
from defillama_tool import DefiLlamaTool
from chainlink_tool import ChainlinkPriceTool
import os

print("=" * 60)
print("CRYPTO RESEARCH AGENT - PHASE 1 DATA FETCHERS TEST")
print("=" * 60)

print("\n[1/4] Testing CoinGecko Market Overview...")
overview = get_market_overview(["BTC", "ETH", "SOL"])
print(f"   Retrieved {len(overview)} assets")
for item in overview[:3]:
    ch = item.get('change_24h', 0) or 0
    print(f"   {item['symbol']}: ${item['price']:,.2f} ({ch:+.2f}%)")

print("\n[2/4] Testing Historical Prices (BTC 7d)...")
hist = get_historical_prices("BTC", days=7)
print(f"   {len(hist)} days of data")

print("\n[3/4] Testing CCXT Public Ticker (Binance BTC)...")
ticker = get_ccxt_ticker("BTC", "binance")
if ticker:
    print(f"   Last: ${ticker['last']}, 24h: {ticker.get('change_24h', 'N/A')}%")

print("\n[4/4] Testing On-Chain Tools (Dune + DeFiLlama)...")
dune = DuneOnChainTool()
print(f"   Dune available (has API key): {dune.is_available()}")

defi = DefiLlamaTool()
protos = defi.get_all_protocols()
print(f"   DeFiLlama protocols: {len(protos)}")

yields = defi.get_yields()
print(f"   DeFiLlama yield pools: {len(yields)}")

print("\n[5/5] Testing Chainlink Oracle...")
chainlink = ChainlinkPriceTool()
eth_price = chainlink.get_latest_price("ETH/USD")
print(f"   ETH/USD Chainlink: ${eth_price.get('price', 'N/A')} (updated: {eth_price.get('updated_at', 'N/A')})")

print("\n" + "=" * 60)
print("✅ Phase 1 Data Layer Test Complete! (Including Chainlink)")
print("   Next: Wire into tools/ and build basic agent loop.")
print("=" * 60)
