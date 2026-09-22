"""Unit tests for alert_engine threshold + cooldown logic (no network)."""

from datetime import datetime, timezone, timedelta

from src.alerts.alert_engine import evaluate_alerts, should_alert, format_alert_message


def test_first_observation_seeds_state_no_alert():
    state = {"assets": {}}
    prices = [{"symbol": "ZEC", "price": 50.0, "source": "kraken", "change_24h": 2.0}]
    alerts, state = evaluate_alerts(prices, state, threshold_pct=5, cooldown_minutes=60)
    assert alerts == []
    assert state["assets"]["ZEC"]["last_price"] == 50.0
    assert "last_alert_price" not in state["assets"]["ZEC"]


def test_threshold_triggers_alert():
    state = {
        "assets": {
            "ZEC": {"last_price": 50.0, "last_alert_price": 50.0},
        }
    }
    prices = [
        {
            "symbol": "ZEC",
            "price": 54.0,  # +8%
            "source": "kraken",
            "change_24h": 11.0,
        }
    ]
    now = datetime(2026, 9, 22, 12, 0, tzinfo=timezone.utc)
    alerts, state = evaluate_alerts(
        prices, state, threshold_pct=5, cooldown_minutes=60, now=now
    )
    assert len(alerts) == 1
    assert alerts[0]["symbol"] == "ZEC"
    assert abs(alerts[0]["pct_vs_last"] - 8.0) < 0.01
    assert "ZEC alert:" in alerts[0]["message"]
    assert "kraken" in alerts[0]["message"]
    assert state["assets"]["ZEC"]["last_alert_price"] == 54.0
    assert state["assets"]["ZEC"]["last_alert_at"] == now.isoformat()


def test_below_threshold_no_alert():
    state = {
        "assets": {
            "XLM": {"last_price": 0.10, "last_alert_price": 0.10},
        }
    }
    prices = [{"symbol": "XLM", "price": 0.103, "source": "kraken", "change_24h": 1.0}]
    alerts, state = evaluate_alerts(prices, state, threshold_pct=5, cooldown_minutes=60)
    assert alerts == []
    assert state["assets"]["XLM"]["last_price"] == 0.103


def test_cooldown_suppresses_alert():
    now = datetime(2026, 9, 22, 12, 0, tzinfo=timezone.utc)
    state = {
        "assets": {
            "FIRO": {
                "last_price": 1.0,
                "last_alert_price": 1.0,
                "last_alert_at": (now - timedelta(minutes=30)).isoformat(),
            }
        }
    }
    prices = [{"symbol": "FIRO", "price": 1.10, "source": "coingecko", "change_24h": 12.0}]
    alerts, _ = evaluate_alerts(
        prices, state, threshold_pct=5, cooldown_minutes=60, now=now
    )
    assert alerts == []


def test_cooldown_expired_allows_alert():
    now = datetime(2026, 9, 22, 12, 0, tzinfo=timezone.utc)
    state = {
        "assets": {
            "FIRO": {
                "last_price": 1.0,
                "last_alert_price": 1.0,
                "last_alert_at": (now - timedelta(minutes=90)).isoformat(),
            }
        }
    }
    prices = [{"symbol": "FIRO", "price": 1.10, "source": "coingecko", "change_24h": 12.0}]
    alerts, state = evaluate_alerts(
        prices, state, threshold_pct=5, cooldown_minutes=60, now=now
    )
    assert len(alerts) == 1
    assert alerts[0]["symbol"] == "FIRO"


def test_downside_move_also_alerts():
    state = {
        "assets": {
            "ZEC": {"last_price": 100.0, "last_alert_price": 100.0},
        }
    }
    prices = [{"symbol": "ZEC", "price": 90.0, "source": "kraken", "change_24h": -8.0}]
    alerts, _ = evaluate_alerts(prices, state, threshold_pct=5, cooldown_minutes=60)
    assert len(alerts) == 1
    assert alerts[0]["pct_vs_last"] == -10.0


def test_format_alert_message():
    msg = format_alert_message("ZEC", 1637.0, "kraken", 7.8, 11.0, 5.0)
    assert msg == (
        "ZEC alert: $1,637.00 on kraken (+7.8% vs last check / +11.0% 24h). "
        "Threshold 5%."
    )


def test_should_alert_uses_last_price_when_no_alert_price():
    state = {"assets": {"XLM": {"last_price": 0.2}}}
    fire, pct = should_alert("XLM", 0.22, state, threshold_pct=5, cooldown_minutes=60)
    assert fire is True
    assert abs(pct - 10.0) < 0.01
