# Crypto Research Agent

**Autonomous LLM-powered crypto intelligence system** built entirely with free APIs and local models.

This project delivers a production-ready Research Agent that autonomously gathers market data, on-chain signals, news, and trusted oracle prices, then synthesizes them into clear, actionable daily or on-demand briefings.

It serves as a strong foundation for more advanced multi-agent systems while already providing immediate practical value to traders and researchers.

## Why This Project Stands Out

- **Strong Portfolio / Resume Value**: Demonstrates real agentic capabilities (tool calling, multi-source reasoning, orchestration), crypto domain expertise, production engineering (retries, logging, caching, error handling), and full end-to-end delivery (backend agent + dashboard + bots + scheduling).
- **Practical Usefulness**: Saves hours of manual research every day by delivering consistent, multi-perspective intelligence from decentralized and centralized sources.
- **Zero Ongoing Cost**: Runs 100% on your hardware using free tiers (Ollama, CoinGecko, CCXT public endpoints, Dune free tier, DeFiLlama, Chainlink oracles via public RPC).
- **Production-Ready Features**: Interactive Telegram & Discord bots, cron-based autonomous scheduling, centralized logging, tenacity retries on all external calls, and graceful degradation.
- **On-Chain Depth**: Integrates Dune Analytics (whale activity, stablecoin flows, DEX volume) + Chainlink decentralized price feeds + DeFiLlama yields/TVL for richer insights than simple price bots.

## Real-World Use Case

**Active crypto trader or small portfolio manager who wants reliable daily intelligence without spending 1–2 hours every morning manually checking charts, news, and on-chain data.**

### Typical Daily Workflow

1. **8:00 AM — Autonomous Morning Briefing**  
   The cron job automatically triggers the Research Agent. It pulls:
   - Trusted prices from Chainlink oracles (manipulation-resistant, used by major DeFi protocols)
   - On-chain signals via Dune (large whale transfers, stablecoin movements, DEX activity)
   - Protocol TVL changes and yield opportunities via DeFiLlama
   - Latest news and market sentiment (Fear & Greed Index)
   
   A structured, balanced briefing is generated and pushed directly to your Telegram or Discord channel (or viewed in the dashboard). You read it on your phone while having coffee.

2. **Decision Support**  
   The report presents clear sections: Key Observations, Bull Case, Bear Case / Risks, and Sources.  
   Example insight the agent might surface:  
   *"ETH shows significant whale accumulation over the last 24h alongside rising DEX volume. Chainlink ETH/USD feed confirms price stability. Positive news flow detected. Risk: High leverage in perpetuals."*

3. **Deeper Analysis (Optional)**  
   Open the Streamlit dashboard to:
   - Explore interactive price charts
   - Adjust your watchlist
   - Trigger an on-demand deep briefing for any specific asset
   - Review system health and recent logs

4. **Throughout the Day — Quick Queries**  
   Message your Telegram or Discord bot with `/briefing SOL` or `!briefing market` for instant focused updates without opening a browser.

5. **Evening Review**  
   Run another on-demand report or compare the morning thesis against actual price action. The agent’s consistent, emotion-free analysis helps you stay disciplined.

### Who Benefits Most
- Solo traders tired of information overload
- Content creators / newsletter writers who need daily alpha
- Small fund analysts or family office researchers
- Anyone building toward a fully autonomous trading desk

This system turns hours of fragmented research into a 5–10 minute daily ritual while improving consistency and reducing emotional bias.

## Key Features

- **Multi-Source Research Agent**: Synthesizes Chainlink prices, Dune on-chain data, DeFiLlama metrics, CoinGecko market data, news, and sentiment using CrewAI + local LLM.
- **Interactive Bots**: Telegram (`/briefing`) and Discord (`!briefing`) for on-demand reports.
- **Autonomous Scheduling**: Cron-powered daily briefings with automatic delivery to Telegram/Discord Webhook + full logging.
- **Professional Dashboard**: Streamlit UI with live briefings, market overview, interactive Plotly charts, watchlist management, and system status.
- **Production Reliability**: Tenacity retry logic on all data tools, centralized rotating logs, graceful error handling, and clear user feedback.
- **Decentralized Oracle Integration**: Chainlink Price Feeds (BTC, ETH, SOL, LINK) for trusted, on-chain verifiable prices.
- **Strong Safety**: Prominent disclaimers in UI and every generated report. Never touches private keys or real funds.

## Phase 1 Price Alerts (FIRO / XLM / ZEC)

Get Telegram pings on % moves — **no Ollama required**.

```bash
cp .env.example .env   # set TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID
python run_price_alerts.py          # continuous loop
python run_price_alerts.py --once   # cron-friendly single poll
```

Full setup: see [PHASE1_ALERTS.md](PHASE1_ALERTS.md).

## Quick Start

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) running locally
- Git

### 2. Setup
```bash
git clone <your-repo-url>
cd crypto_research_agent

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

ollama pull llama3.1:8b   # or your preferred model

cp .env.example .env
# Edit .env and add your free Dune API key (from dune.com)
```

### 3. Test Core Agent
```bash
python run_briefing.py
```

### 4. Interactive Bots (Recommended)
```bash
# Terminal 1 - Telegram
python -m src.triggers.telegram_bot

# Terminal 2 - Discord
python -m src.triggers.discord_bot
```
Send `/briefing` (Telegram) or `!briefing` (Discord) to receive a live report.

### 5. Daily Autonomous Reports (Cron)
```bash
bash setup_cron.sh
```
This adds a job that runs every day at 8:00 AM and delivers the briefing automatically.

Test manually anytime:
```bash
python -m src.scheduler.daily_briefing
```

### 6. Launch Dashboard
```bash
streamlit run src/ui/app.py
```

## Project Structure
```
crypto_research_agent/
├── src/
│   ├── data/          # Data fetchers (CoinGecko, CCXT, Dune, DeFiLlama, Chainlink)
│   ├── tools/         # LLM-callable tool wrappers with retry logic
│   ├── agent/         # CrewAI Research Agent + prompts
│   ├── triggers/      # Telegram + Discord bots
│   ├── scheduler/     # Headless daily briefing runner for cron
│   ├── alerts/        # HTTP price alerts (Kraken/CoinGecko → Telegram)
│   ├── utils/         # Logger and shared utilities
│   └── ui/            # Streamlit dashboard
├── tests/
├── data/              # Runtime alert state (gitignored)
├── logs/
├── .env.example
├── requirements.txt
├── run_briefing.py
├── run_price_alerts.py
├── setup_cron.sh
├── PHASE1_ALERTS.md
├── PRODUCT_GUIDE.md
└── README.md
```

## Architecture Highlights
- **Data Layer**: Free public APIs + on-chain oracles (Chainlink via web3.py)
- **Tool Layer**: Wrapped with tenacity retries and smart caching
- **Agent Layer**: CrewAI-powered Research Agent with strong system prompt and source attribution
- **Delivery Layer**: Bots (interactive) + Scheduler (autonomous) + Dashboard (visual)
- **Observability**: Centralized logging + clear error messages

## Important Disclaimers
This is an **automation and research tool only**, not financial advice.  
Crypto markets are extremely volatile and high-risk. Never share private keys or API secrets with write permissions. Always review agent outputs before making any trading decisions. Past performance or signals do not guarantee future results.

## License
MIT License — free for personal and portfolio use. See `LICENSE` for full terms and additional financial disclaimer.

---

Built as a high-quality, production-minded agentic crypto project in 2026. Ready for portfolio demonstration or further extension into multi-agent systems.

**Next Steps for Users**
- Configure your Dune API key and test a full briefing
- Set up the cron job for daily autonomous reports
- Explore the Streamlit dashboard
- (Optional) Replace placeholder Dune query IDs with high-quality public ones for richer on-chain signals