import pytest

from config import REQUIRED_SETTINGS, ConfigurationError, missing_settings, require_settings

COMPLETE = {name: "x" for name in REQUIRED_SETTINGS}


def test_complete_settings_pass():
    require_settings(COMPLETE)


def test_api_keys_are_not_required_settings():
    assert "FINNHUB_API_KEY" not in REQUIRED_SETTINGS
    assert "ANTHROPIC_API_KEY" not in REQUIRED_SETTINGS


def test_all_missing_settings_are_listed_at_once():
    environ = {k: v for k, v in COMPLETE.items() if k not in ("IB_TRADING_MODE", "AGENT_MAX_TRADE_EUR")}
    with pytest.raises(ConfigurationError, match="IB_TRADING_MODE, AGENT_MAX_TRADE_EUR. Copy .env.example"):
        require_settings(environ)


@pytest.mark.parametrize("value", ["", "   "])
def test_empty_values_count_as_missing(value):
    assert missing_settings({**COMPLETE, "SESSION_COOKIE_SECURE": value}) == ["SESSION_COOKIE_SECURE"]
