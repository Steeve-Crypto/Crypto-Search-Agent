#!/bin/bash
# Crypto Research Agent - Cron Setup Script
# Run with: bash setup_cron.sh

PROJECT_DIR="/home/workdir/artifacts/crypto_research_agent"  # Update this to your actual path
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
LOG_DIR="$PROJECT_DIR/logs"

# Create logs dir if missing
mkdir -p "$LOG_DIR"

# Daily briefing at 8:00 AM server time
CRON_JOB="0 8 * * * cd $PROJECT_DIR && $VENV_PYTHON -m src.scheduler.daily_briefing >> $LOG_DIR/cron.log 2>&1"

echo "=== Current crontab ==="
crontab -l 2>/dev/null || echo "No crontab yet"

echo -e "\n=== Adding new cron job ==="
echo "$CRON_JOB" | crontab -

echo -e "\n=== New crontab ==="
crontab -l

echo -e "\n✅ Cron setup complete! Daily briefing scheduled at 8:00 AM."
echo "Check logs at: $LOG_DIR/cron.log"
echo "Make sure to update PROJECT_DIR and .env with your tokens."