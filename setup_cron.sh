#!/bin/bash
# Crypto Research Agent - Cron Setup Helper
# This script helps you add a daily scheduled briefing.
# It is safe to run multiple times (it will overwrite the previous job).
#
# IMPORTANT: Edit the lines below with your actual paths before running.

# === EDIT THESE TWO LINES ===
PROJECT_DIR="$(pwd)"                    # Automatically uses current directory (recommended)
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"   # Path to your virtualenv Python

LOG_DIR="$PROJECT_DIR/logs"

# Create logs directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Daily briefing at 8:00 AM local server time (adjust hour if needed)
CRON_JOB="0 8 * * * cd $PROJECT_DIR && $VENV_PYTHON -m src.scheduler.daily_briefing >> $LOG_DIR/cron.log 2>&1"

echo "=== Current crontab ==="
crontab -l 2>/dev/null || echo "No existing crontab found."

echo -e "\n=== Adding / Updating daily briefing job ==="
echo "$CRON_JOB" | crontab -

echo -e "\n=== Updated crontab ==="
crontab -l

echo -e "\n✅ Cron job added successfully!"
echo "   The agent will run every day at 8:00 AM and push reports to Telegram/Discord (if configured)."
echo "   Logs: $LOG_DIR/cron.log"
echo ""
echo "Tip: Test manually first with: python -m src.scheduler.daily_briefing"