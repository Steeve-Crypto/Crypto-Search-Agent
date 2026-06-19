# Crypto Research Agent

**Autonomous LLM-powered crypto intelligence system** — built with 100% free APIs and local LLMs.

This is the foundation for a full "Crypto Department" multi-agent system. Phase 1 delivers a powerful single Research Agent that produces daily/on-demand briefings with price, news, **and on-chain signals** (whales, stablecoins, DEX activity via Dune + DeFiLlama).

## Why This Project?

- **Resume Gold**: Demonstrates real agentic engineering (tool use, reasoning, multi-source synthesis), crypto domain knowledge, production concerns (logging, safety, caching), and end-to-end system design.
- **Monetization Path**: Sell on Gumroad as script bundle + prompt pack → evolve to micro-SaaS dashboard.
- **Zero Ongoing Cost**: Runs entirely on your hardware + free tiers (Ollama + CoinGecko + CCXT public + Dune free + DeFiLlama).

## Current Status (v1.5 - Phase 4 COMPLETE + More Tools — Gumroad Ready)

**This project is now packaged and ready to sell on Gumroad.**

- ✅ All previous phases complete
- ✅ Strong financial disclaimers added throughout (UI, agent output, docs)
- ✅ Dune query IDs made configurable via environment variables
- ✅ Professional Gumroad packaging script + clean PRODUCT_GUIDE.md
- ✅ MIT License with additional financial disclaimer
- Ready for one-time sale or as foundation for hosted micro-SaaS

- ✅ Specs v1.1 with full Dune + DeFiLlama Integration
- ✅ Phase 1 Complete: Environment + Core Data Fetchers (CoinGecko, CCXT, Dune, DeFiLlama)
- ✅ Phase 2 Complete: Prompt engineering, Tool calling, CrewAI Research Agent + **Telegram + Discord bot triggers**
- ✅ **Scheduling with cron** + standalone daily briefing pusher (Telegram + Discord Webhook)
- ✅ **Refined error handling** across data layer, agent, tools, and triggers (centralized logging, graceful degradation, **tenacity retries** on all API calls, detailed error messages)
- On-chain intelligence (Dune + DeFiLlama) live from day one
- Full support for scheduled autonomous daily reports + on-demand via chat bots

## Quick Start (Phase 1)

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) installed and running
- Git

### 2. Setup
```bash
git clone <your-repo>
cd crypto_research_agent

# Create venv
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Pull recommended local model (or choose another)
ollama pull llama3.1:8b

# Copy and edit env
cp .env.example .env
# Edit .env — add your DUNE_API_KEY (free from dune.com)
```

### 3. Run Phase 1 Data Test
```bash
python src/data/test_data_fetchers.py
```

### 4. Run Phase 2 Research Agent (Core Briefing)
```bash
python run_briefing.py
```

### 5. Run Interactive Bots (on-demand /briefing)
```bash
# Telegram (set TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID in .env)
python -m src.triggers.telegram_bot

# Discord (set DISCORD_BOT_TOKEN in .env)
python -m src.triggers.discord_bot
```
Send `!briefing` (Discord) or `/briefing` (Telegram) to trigger a live report.

### 6. Run Scheduled Daily Briefing (via cron - recommended)

**One-click setup:**
```bash
bash setup_cron.sh
```
```bash
# Test manually first
python -m src.scheduler.daily_briefing

# Then set up cron (edit crontab):
# crontab -e
# Add line (example: every day at 08:00 server time):
# 0 8 * * * cd /absolute/path/to/crypto_research_agent && /absolute/path/to/.venv/bin/python -m src.scheduler.daily_briefing >> logs/cron.log 2>&1

# The script automatically sends to Telegram + Discord Webhook if configured in .env
# It falls back to printing the full report to stdout (visible in cron logs) if no channels set.
```

For full UI (Phase 3 coming): `streamlit run src/ui/app.py`

See detailed setup in `docs/SETUP.md` (to be added in Phase 1).

## Project Structure
```
crypto_research_agent/
├── src/
│   ├── data/          # Pure Python fetchers (CoinGecko, CCXT, Dune, DefiLlama) + error handling
│   ├── tools/         # LLM-callable tool wrappers
│   ├── agent/         # CrewAI Research Agent + refined prompts & error handling
│   ├── triggers/      # Telegram bot + Discord bot (interactive /briefing commands)
│   ├── scheduler/     # daily_briefing.py — headless cron runner (sends to Telegram + Discord Webhook)
│   ├── utils/         # Centralized logger + shared utilities
│   └── ui/            # Streamlit dashboard (Phase 3)
├── config/            # YAML configs, watchlists
├── docs/              # Additional guides
├── logs/              # Rotating app.log + cron.log
├── .env
├── requirements.txt
├── run_briefing.py
└── README.md
```

## Key Features (MVP Target)
- Pulls live market data + on-chain signals (Dune whales/flows + DeFiLlama TVL/yields)
- LLM-powered balanced briefings with clear sections, risks, and sources
- **Interactive triggers**: Telegram (/briefing) + Discord (!briefing) bots
- **Autonomous scheduling**: Cron-powered daily reports pushed to Telegram + Discord Webhook
- **Production-grade error handling**: Centralized logging (console + rotating file), graceful fallbacks, detailed user-friendly errors, agent-level try/except
- Fully local (Ollama) & auditable
- Zero ongoing cost (free APIs + local LLM)

## Specs & Architecture
Full technical specification (including the new Dune integration section):
→ `Crypto_Research_Agent_Specs_v1.1_Full.pdf` (in parent artifacts folder)

## Phase Roadmap (from Specs)
- **Phase 1**: Environment + Core Data Fetchers + basic agent loop **COMPLETE**
- **Phase 2**: Prompt engineering + high-quality tool calling + bots + scheduling **COMPLETE**
- **Phase 3 COMPLETE**: Full Streamlit Dashboard with Live Briefing, Market Overview, Interactive Charts (Plotly), Watchlist management, and System Status
- **Phase 4 COMPLETE**: Strong disclaimers, configurable Dune queries, Gumroad packaging script, PRODUCT_GUIDE.md, LICENSE
- **Phase 5+**: Multi-agent "Crypto Department" (Risk Manager, Execution Trader, Reflection agents) + paper trading

## Important Disclaimers
This is an **automation and research tool**, not financial advice. Never share private keys. Always review outputs before making decisions. Crypto markets are high-risk.

## License & Contribution
MIT for personal/portfolio use. Commercial use of the packaged product follows Gumroad terms you set.

Built as a portfolio + monetizable project in the 2026 agentic crypto wave.

---

**Next immediate tasks**:
- Test everything: `python run_briefing.py`, then bots, then `python -m src.scheduler.daily_briefing`
- Set up your cron job for daily autonomous reports (see section above)
- (Optional) Add your real public Dune query_ids in `src/data/dune_tool.py` for richer on-chain data
- Phase 3: Streamlit dashboard + watchlist management UI
- Phase 5+: Expand to full multi-agent "Crypto Department" (Research + Risk + Execution agents)
