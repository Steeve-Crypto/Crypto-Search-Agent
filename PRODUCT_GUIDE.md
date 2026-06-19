# Crypto Research Agent — Product & User Guide

## Overview

**Crypto Research Agent** is an autonomous, LLM-powered crypto intelligence system that acts as your personal 24/7 research department.

It uses local language models and 100% free APIs to continuously gather trusted market prices (via Chainlink decentralized oracles), on-chain signals (whale movements, stablecoin flows, DEX activity via Dune), DeFi yields and TVL (DeFiLlama), news, and sentiment — then synthesizes everything into clear, balanced, and traceable briefings.

This is a complete, production-minded MVP designed for serious crypto participants who want consistent, high-quality intelligence without spending hours every day on manual research.

## Real-World Use Case

**Active trader or portfolio manager who wants reliable daily intelligence without information overload.**

### A Typical Day

**8:00 AM – Morning Briefing (Fully Automatic)**  
A cron job triggers the Research Agent overnight. It pulls:
- Manipulation-resistant prices from Chainlink oracles
- On-chain whale accumulation or distribution signals via Dune
- Stablecoin flows and DEX volume
- Protocol TVL changes and yield opportunities
- Latest news and market sentiment

The agent produces a structured report with Key Observations, Bull Case, Bear Case/Risks, and full source attribution. The report is automatically delivered to your Telegram or Discord channel.

You read the briefing on your phone in 5–10 minutes while having coffee — no browser tabs, no scattered data sources.

**Decision Time**  
Example insight the system might highlight:  
"ETH shows notable whale accumulation in the last 24 hours alongside rising DEX volume. Chainlink ETH/USD oracle confirms price at $X with recent round data. Positive news sentiment detected. Risk note: Elevated funding rates in perpetual futures."

You now have a clear, multi-source thesis to consider instead of guessing or reacting emotionally.

**Mid-Day Quick Checks**  
Message your Telegram or Discord bot:  
`/briefing SOL` or `!briefing market`  
Get an instant focused update without leaving your workflow.

**Evening Review**  
Open the Streamlit dashboard to explore interactive charts, run an on-demand deep briefing, or review how the morning thesis played out.

### Who Benefits Most
- Solo traders and investors tired of fragmented research
- Newsletter writers and content creators needing daily alpha
- Small fund analysts or family offices
- Developers building toward fully autonomous trading systems
- Anyone who wants consistent, emotion-free market intelligence every single day

This system turns hours of manual work into a short, high-signal daily ritual while providing traceable reasoning and on-chain depth most simple bots miss.

## What You Receive

- Complete, clean Python codebase (CrewAI agent + all supporting modules)
- Research Agent with expanded tools: Chainlink oracles, Dune on-chain queries, DeFiLlama, CoinGecko, news, and Fear & Greed Index
- Professional Streamlit dashboard featuring live briefings, interactive Plotly charts, watchlist management, and system status
- Telegram and Discord bot integrations for instant on-demand reports
- Cron scheduler script for fully autonomous daily briefings with delivery to chat platforms
- Production features: tenacity retry logic on all external calls, centralized rotating logs, graceful error handling
- Strong financial disclaimers in the UI and every generated report
- Full documentation and easy one-command cron setup

## Key Features

- **Trusted Price Data**: Chainlink decentralized oracles (BTC, ETH, SOL, LINK) — the same feeds powering major DeFi protocols
- **On-Chain Intelligence**: Whale activity, stablecoin flows, and DEX volume via Dune Analytics (free tier)
- **DeFi Context**: Real-time TVL and yield data via DeFiLlama
- **Multi-Source Synthesis**: LLM agent reasons across prices, on-chain signals, news, and sentiment
- **Multiple Delivery Channels**: Interactive bots + autonomous cron scheduling + beautiful dashboard
- **Zero Ongoing Cost**: Runs entirely on your machine with free APIs and local Ollama models
- **Extensible & Auditable**: Clean architecture, clear source attribution in every report, easy to add new agents or data sources later

## Technical Highlights

- Built with CrewAI for agent orchestration
- Local LLM support via Ollama (llama3.1, Mistral, Qwen, etc.)
- Web3.py integration for Chainlink Price Feeds
- Tenacity for robust API retries
- Streamlit + Plotly for professional visualizations
- Full support for Telegram and Discord delivery

## Getting Started

See the included `README.md` for detailed quick-start instructions, including:
- Environment setup
- Running your first briefing
- Setting up Telegram/Discord bots
- One-command cron scheduling with `setup_cron.sh`
- Launching the Streamlit dashboard

## Important Disclaimers

This is an **automation and research tool only** — not financial advice.  
Cryptocurrency markets are highly volatile and involve substantial risk of loss. Never share private keys or write-enabled API credentials. Always independently verify any insights before making trading or investment decisions. The developers accept no liability for any financial losses incurred through use of this software.

## License

MIT License. Free for personal and portfolio use. See the included `LICENSE` file for full terms and the additional financial disclaimer.

---

Thank you for using Crypto Research Agent.

This system was built to demonstrate high-quality agentic engineering in the crypto domain while delivering genuine daily value from day one. It is designed to be reliable, transparent, and easy to extend.