#!/usr/bin/env python3
"""
Entrypoint for Telegram price alerts (FIRO / XLM / ZEC).

Usage:
  python run_price_alerts.py              # continuous loop
  python run_price_alerts.py --once       # single poll (cron/CI)
  python run_price_alerts.py --once --dry-run
"""

from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

load_dotenv()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Crypto price alerts → Telegram")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single poll cycle then exit (for cron/systemd)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Evaluate alerts but do not send Telegram messages",
    )
    args = parser.parse_args(argv)

    from src.alerts.runner import run_loop, run_once

    if args.once:
        run_once(dry_run=args.dry_run)
    else:
        try:
            run_loop(dry_run=args.dry_run)
        except KeyboardInterrupt:
            print("\nStopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
