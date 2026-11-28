import pytest

from config import REQUIRED_SETTINGS, ConfigurationError, missing_settings, require_settings

COMPLETE = {name: "x" for name in REQUIRED_SETTINGS}


def test_complete_settings_pass():
    require_settings(COMPLETE)


def test_all_missing_settings_are_listed_at_once():
    environ = {k: v for k, v in COMPLETE.items() if k not in ("ANTHROPIC_API_KEY", "FINNHUB_API_KEY")}
    with pytest.raises(ConfigurationError, match="FINNHUB_API_KEY, ANTHROPIC_API_KEY. Copy .env.example"):
        require_settings(environ)


@pytest.mark.parametrize("value", ["", "   ", "your_finnhub_api_key_here"])
def test_empty_and_placeholder_values_count_as_missing(value):
    assert missing_settings({**COMPLETE, "FINNHUB_API_KEY": value}) == ["FINNHUB_API_KEY"]
