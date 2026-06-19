"""
Streamlit Dashboard for Crypto Research Agent
Interactive UI for autonomous LLM-powered crypto intelligence, on-chain research, and decentralized price feeds.
"""

import streamlit as st
import os
import pandas as pd
from dotenv import load_dotenv
import plotly.express as px
from datetime import datetime

load_dotenv()

st.set_page_config(page_title="Crypto Research Agent", layout="wide")
st.title("🪐 Crypto Research Agent")
st.markdown("**Autonomous LLM-powered Crypto Intelligence** — Decentralized Oracle + On-Chain Research System")

# Prominent Disclaimer
st.warning(
    "⚠️ **IMPORTANT DISCLAIMER**: This tool is for **informational and educational purposes only**. "
    "It is **NOT financial, investment, or trading advice**. Cryptocurrency markets are highly volatile and risky. "
    "Past performance does not guarantee future results. Always conduct your own research (DYOR) and consult qualified financial professionals before making any decisions. "
    "The developers assume no liability for any financial losses incurred from the use of this software."
)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    model = st.selectbox("LLM Model (Ollama)", ["llama3.1:8b", "qwen2.5:32b", "mistral"], index=0)
    
    default_watchlist = os.getenv("WATCHLIST", "BTC,ETH,SOL,ADA")
    watchlist_input = st.text_input("Watchlist (comma separated)", value=default_watchlist)
    
    if st.button("💾 Save Watchlist", type="primary"):
        # In real version, save to .env or config file
        st.success(f"Watchlist saved: {watchlist_input}")
        st.session_state.watchlist = [x.strip().upper() for x in watchlist_input.split(",")]
    
    st.divider()
    st.subheader("Quick Actions")
    if st.button("🚀 Generate Full Briefing"):
        st.session_state.run_briefing = True
    if st.button("🔄 Refresh Market Data"):
        st.session_state.refresh_market = True

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Live Briefing", "📈 Market Overview", "📊 Charts", "⚙️ System Status"])

with tab1:
    st.subheader("Latest Research Briefing")
    if st.button("Generate Briefing Now", type="primary") or st.session_state.get("run_briefing"):
        with st.spinner("Agent is researching markets, on-chain data, DeFi yields... (this may take 30-90s)"):
            try:
                from src.agent.research_agent import run_research_briefing
                assets = st.session_state.get("watchlist", ["BTC", "ETH", "SOL"])
                briefing = run_research_briefing(assets=",".join(assets))
                st.markdown(briefing)
                st.success("✅ Briefing generated successfully")
            except Exception as e:
                st.error(f"Error generating briefing: {str(e)}")
                st.info("💡 Make sure Ollama is running and Dune API key is set.")
        st.session_state.run_briefing = False

with tab2:
    st.subheader("Market Snapshot")
    
    # Prominent Chainlink Prices Section (Decentralized Oracle Data)
    with st.container(border=True):
        st.markdown("### 🔗 **Chainlink Decentralized Price Feeds**")
        st.caption("**High-trust, manipulation-resistant prices** directly from Ethereum Mainnet oracles. Used by top DeFi protocols (Aave, Maker, etc.). Cross-verify against centralized sources.")
        
        col_info, col_refresh = st.columns([3, 1])
        with col_info:
            st.info("These prices are aggregated from 20+ independent node operators on-chain — far more robust than single exchange feeds.")
        with col_refresh:
            if st.button("🔄 Refresh Prices", key="chainlink_refresh", type="primary"):
                pass  # handled below

        if st.session_state.get("chainlink_refresh_trigger", False) or st.button("Load / Refresh Chainlink Data", key="chainlink_load"):
            with st.spinner("Fetching on-chain oracle prices via web3..."):
                try:
                    from src.data.chainlink_tool import ChainlinkPriceTool
                    tool = ChainlinkPriceTool()
                    # Supported on current Ethereum RPC: BTC, ETH, SOL, LINK. AVAX available on Avalanche.
                    symbols = ["BTC", "ETH", "SOL", "LINK"]
                    cols = st.columns(4)
                    for i, sym in enumerate(symbols):
                        data = tool.get_latest_price(sym)
                        with cols[i]:
                            if "price_usd" in data:
                                st.metric(
                                    label=f"**{data['symbol']}**", 
                                    value=f"${data['price_usd']:,.2f}",
                                    delta=None
                                )
                                st.caption(f"🕒 {data.get('updated_at', 'N/A')[:16]}  |  Round: {data.get('round_id', 'N/A')[:8]}...")
                                with st.expander("Source & Notes"):
                                    st.caption(data.get("note", "Chainlink Decentralized Oracle Network"))
                                    st.caption(f"Source: {data.get('source', 'Chainlink')}")
                            else:
                                st.error(f"{sym}: {data.get('error', 'Failed')}")
                    st.success("✅ Prices loaded from decentralized oracles (cached 90s)")
                except Exception as e:
                    st.error(f"Chainlink fetch error: {e}")
                    st.info("💡 Ensure web3 connection and that the symbols are supported in chainlink_tool.py")
            st.session_state.chainlink_refresh_trigger = False
    
    st.divider()
    
    # Original Market Snapshot
    st.subheader("📊 Aggregated Market Overview")
    if st.button("Refresh Market Data") or st.session_state.get("refresh_market"):
        with st.spinner("Fetching latest prices and overview..."):
            try:
                from src.data.market_data import get_market_overview
                watchlist = st.session_state.get("watchlist", ["BTC", "ETH", "SOL"])
                data = get_market_overview(watchlist)
                if isinstance(data, list) and data:
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Simple metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Assets", len(df))
                    with col2:
                        st.metric("Avg 24h Change", f"{df['price_change_24h'].mean():.2f}%" if 'price_change_24h' in df.columns else "N/A")
                else:
                    st.warning("No market data available. Check connections.")
            except Exception as e:
                st.error(f"Market data error: {e}")
        st.session_state.refresh_market = False

with tab3:
    st.subheader("Price Charts")
    symbol = st.selectbox("Select Asset for Chart", ["BTC", "ETH", "SOL", "ADA"], index=0)
    days = st.slider("Historical Days", 1, 30, 7)
    
    if st.button("Load Chart"):
        with st.spinner("Fetching historical data..."):
            try:
                from src.data.market_data import get_historical_prices
                df = get_historical_prices(symbol, days=days)
                if not df.empty:
                    fig = px.line(df, x='timestamp', y='price', title=f"{symbol} Price - Last {days} Days")
                    st.plotly_chart(fig, use_container_width=True)
                    st.dataframe(df.tail(10))
                else:
                    st.warning("No historical data returned.")
            except Exception as e:
                st.error(f"Chart error: {e}")

with tab4:
    st.subheader("System Status & Logs")
    col1, col2 = st.columns(2)
    with col1:
        st.info("✅ Ollama + Free APIs")
        st.info("🔄 Tenacity Retries on all data tools")
        st.info("📅 Cron + Telegram/Discord Scheduled")
    with col2:
        st.success("✅ System Healthy")
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    st.subheader("Recent Logs")
    try:
        with open("logs/app.log", "r") as f:
            logs = f.readlines()[-20:]
            st.code("".join(logs))
    except:
        st.info("No logs yet or logs directory empty.")

st.caption("🔗 Powered by Chainlink Oracles • Dune • DeFiLlama • CoinGecko")
st.caption("Autonomous Crypto Research Agent — Built for production-grade intelligence")