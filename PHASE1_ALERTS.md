# Phase 1 — Telegram Price Alerts

Phone pings when FIRO / XLM / ZEC move by your threshold (default 5%).  
**No Ollama required** — alerts use pure HTTP (Kraken + CoinGecko).

## Setup

1. Copy env and edit:
   ```bash
   cp .env.example .env
   ```
2. Create a Telegram bot with [@BotFather](https://t.me/BotFather) → set `TELEGRAM_BOT_TOKEN`.
3. Get your chat id ([@userinfobot](https://t.me/userinfobot) or `getUpdates`) → set `TELEGRAM_CHAT_ID`.
4. Confirm watchlist / thresholds in `.env`:
   - `WATCHLIST=FIRO,XLM,ZEC`
   - `ALERT_THRESHOLD_PCT=5`
   - `ALERT_POLL_SECONDS=300`
   - `ALERT_COOLDOWN_MINUTES=60`
   - `PRICE_ALERT_STATE_PATH=./data/alert_state.json`

Price sources:
- **XLM / ZEC** — Kraken public ticker (`XXLMZUSD`, `XZECZUSD`), CoinGecko fallback
- **FIRO** — CoinGecko id `firo`
- Optional override: `KRAKEN_PAIRS=XLM:XXLMZUSD,ZEC:XZECZUSD`

## Run

Continuous worker (polls every `ALERT_POLL_SECONDS`):
```bash
python run_price_alerts.py
```

Single cycle (cron / systemd / CI):
```bash
python run_price_alerts.py --once
python run_price_alerts.py --once --dry-run   # evaluate only, no Telegram
```

### Cron every 5 minutes
```cron
*/5 * * * * cd /path/to/Crypto-Search-Agent && .venv/bin/python run_price_alerts.py --once >> logs/alerts.log 2>&1
```

### systemd (optional)
Use a simple `Type=simple` service running `python run_price_alerts.py`, or a timer calling `--once`.

## Interactive bot commands

```bash
python -m src.triggers.telegram_bot
```

| Command | Description |
|---------|-------------|
| `/briefing [assets]` | LLM research report (needs Ollama); defaults to `WATCHLIST` |
| `/watch` | Show watchlist + threshold / poll / cooldown |
| `/prices [assets]` | Quick HTTP price snapshot (no LLM) |

## State file

`data/alert_state.json` stores last prices and last-alert timestamps (gitignored).  
Delete it to re-seed baselines without firing alerts on the first poll.

## Tests

```bash
pytest tests/test_alert_engine.py -q
```
