# Crypto Research Agent — Product & User Guide

## Product Name
**Crypto Research Agent v1.5** — Autonomous LLM-Powered Crypto Intelligence System (Full MVP)

## Product Description

**Tired of spending hours every day chasing crypto news, on-chain signals, and market moves?**

**Crypto Research Agent** is your personal 24/7 autonomous crypto intelligence department.

This powerful agentic system uses local LLMs + free APIs to:
- Pull live prices, market data, and exchange tickers
- Analyze on-chain whale activity, stablecoin flows, and DEX volumes (via Dune Analytics)
- Track DeFi yields and protocol TVL (DeFiLlama)
- Fetch latest news + Fear & Greed market sentiment
- Synthesize everything into **clear, balanced daily briefings** with risks, opportunities, and traceable sources

**Standout Features:**
- Beautiful Streamlit dashboard with interactive price charts and editable watchlist
- Instant briefings via Telegram (`/briefing`) or Discord (`!briefing`)
- Fully automated daily reports via cron (pushes directly to your Telegram or Discord)
- Production-ready: automatic retries, detailed logging, graceful error handling
- 100% free to run forever (runs on your hardware with Ollama + generous free API tiers)

Perfect for serious crypto traders, DeFi participants, researchers, and developers building agentic AI systems.

**What users value most**: Real tool-calling LLM agent that reasons across multiple data sources, deep on-chain insights most simple bots miss, and clean extensibility toward a full multi-agent "Crypto Department."

## What You Receive
- Complete, well-structured Python codebase (100% free APIs + open source stack)
- CrewAI-powered Research Agent with expanded tools (News + Fear & Greed Index)
- Professional Streamlit dashboard with live data and visualizations
- Telegram and Discord bot integrations for on-demand reports
- Cron-based scheduler for fully autonomous daily briefings
- On-chain intelligence module via Dune Analytics (free tier)
- DeFiLlama, CoinGecko, and CCXT integrations
- Retry logic with tenacity, centralized logging, and robust error handling
- Full documentation, setup scripts, and example configurations

## Who This Is For
- Crypto traders and investors seeking consistent, intelligent daily briefings
- Developers and researchers learning agentic AI patterns in a real financial domain
- Anyone building their own automated "Crypto Department" or trading intelligence system
- Strong portfolio piece for agentic engineering, AI engineering, or crypto infrastructure roles

## Key Features
✅ Multi-source research (market prices + on-chain metrics + DeFi yields + news + sentiment)  
✅ LLM agent with tool calling and step-by-step reasoning  
✅ Modern Streamlit dashboard with interactive charts and watchlist management  
✅ Instant reports via Telegram or Discord bots  
✅ Scheduled autonomous daily briefings via cron  
✅ 100% free to run (Ollama local models + free API tiers)  
✅ Production-grade reliability: retries, logging, error handling, disclaimers  
✅ Strong financial and legal disclaimers built into the agent output and UI  

## Quick Start (Under 10 Minutes)
1. Install Ollama and pull a model: `ollama pull llama3.1:8b`
2. Unzip or clone this package into a folder
3. Create a virtual environment and install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your free Dune API key (highly recommended for on-chain data)
5. Launch the dashboard: `streamlit run src/ui/app.py`
6. Generate your first professional briefing!

Full setup instructions, troubleshooting, and advanced configuration are in the main `README.md`.

## How to Use the System
- **Interactive Dashboard**: `streamlit run src/ui/app.py`
- **One-off Research Briefing**: `python run_briefing.py`
- **Telegram Bot** (on-demand): `python -m src.triggers.telegram_bot` (then send `/briefing`)
- **Discord Bot** (on-demand): `python -m src.triggers.discord_bot` (then send `!briefing`)
- **Automated Daily Reports**: Run `bash setup_cron.sh` or add the provided line to your crontab. The scheduler automatically delivers reports to your configured Telegram or Discord channels (or prints to logs if none set).

## Important Legal & Risk Notice
This software is provided **strictly for educational, research, and informational purposes only**.

- It does **NOT** constitute financial, investment, trading, tax, or any other form of professional advice.
- Cryptocurrency and DeFi markets involve substantial risk of loss, including total loss of capital.
- AI-generated reports can contain inaccuracies, outdated information, or hallucinations.
- You are **solely and entirely responsible** for any and all decisions made using this tool.
- The authors, contributors, and distributors accept **zero liability** for any financial losses, damages, or other consequences arising from the use of this software.

**Always conduct your own thorough research.** Never invest or trade with money you cannot afford to lose. Past performance is not indicative of future results.

## Customization & Extension
- Edit your watchlist directly in the dashboard sidebar
- Configure custom Dune query IDs in your `.env` file (`DUNE_WHALE_QUERY_ID`, etc.)
- Refine or expand agent prompts in `src/agent/research_agent.py`
- Easily extend the system with additional specialized agents (Risk Manager, Execution, Reporter, etc.) to build a full autonomous trading desk

## Support, Updates & Future Roadmap
This is a complete, production-minded MVP. Planned enhancements in future versions include:
- True multi-agent "Crypto Department" architecture (Risk, Alpha Generation, Execution agents with debate loops)
- Paper-trading and simulated execution layer
- Persistent configuration and user profiles
- Optional hosted / managed service option

For questions or feedback, please refer to the included `README.md` or reach out to the provider.

## License
MIT License (see the `LICENSE` file for full terms). You are free to use, modify, and redistribute this software with appropriate attribution. No warranty is provided of any kind, particularly regarding financial accuracy or suitability for any specific purpose.

---

**Thank you for your purchase.**

This project represents a serious, end-to-end example of agentic system design applied to crypto intelligence. It solves a real, daily pain point while demonstrating production-grade engineering practices.

We hope it serves you well and accelerates your own work in this exciting space.
