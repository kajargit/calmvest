from datetime import datetime

import pytest

from services import markets

LIQUID_HOURS = "20261205:CLOSED;20261207:0900-20261207:1730;20261208:0900-20261208:1730"


@pytest.mark.parametrize("symbol, market", [("AAPL", markets.US), ("BRK.B", markets.US), ("VWCE.DE", markets.XETRA)])
def test_market_is_chosen_by_suffix(symbol, market):
    assert markets.market_for(symbol) is market


@pytest.mark.parametrize("symbol, valid", [
    ("AAPL", True), ("BRK.B", True), ("VWCE.DE", True), ("IS3N.DE", True),
    ("TOOLONG", False), ("V.DE", False), ("TSM1T.TL", False), ("", False),
])
def test_symbol_shapes(symbol, valid):
    assert markets.valid_symbol(symbol) is valid


def test_ib_symbol_and_back():
    assert markets.ib_symbol("VWCE.DE") == "VWCE"
    assert markets.ib_symbol("AAPL") == "AAPL"
    assert markets.app_symbol("VWCE", "EUR") == "VWCE.DE"
    assert markets.app_symbol("AAPL", "USD") == "AAPL"
    assert markets.app_symbol("VOD", "GBP") is None


@pytest.mark.parametrize("currency, stock_type, blocked", [
    ("USD", "ETF", True), ("USD", "COMMON", False), ("EUR", "ETF", False),
])
def test_kid_rule_blocks_only_us_etfs(currency, stock_type, blocked):
    assert markets.kid_blocked(currency, stock_type) is blocked


@pytest.mark.parametrize("now, us_open, xetra_open", [
    (datetime(2026, 12, 2, 8, 30), False, True),
    (datetime(2026, 12, 2, 15, 0), True, True),
    (datetime(2026, 12, 2, 20, 0), True, False),
    (datetime(2026, 12, 2, 21, 0), False, False),
    (datetime(2026, 12, 5, 15, 0), False, False),
])
def test_trading_window_uses_local_time(now, us_open, xetra_open):
    assert markets.in_trading_window(markets.US, now) is us_open
    assert markets.in_trading_window(markets.XETRA, now) is xetra_open


@pytest.mark.parametrize("now, expected", [
    (datetime(2026, 12, 5, 10, 0), False),
    (datetime(2026, 12, 7, 7, 59), False),
    (datetime(2026, 12, 7, 8, 0), True),
    (datetime(2026, 12, 7, 16, 29), True),
    (datetime(2026, 12, 7, 16, 30), False),
])
def test_liquid_hours_are_read_in_exchange_time_zone(now, expected):
    assert markets.open_by_liquid_hours(LIQUID_HOURS, "MET", now) is expected


@pytest.mark.parametrize("liquid_hours", ["", "20261207:0900", "20261207:0900-garbage"])
def test_unreadable_liquid_hours_fail_loudly(liquid_hours):
    with pytest.raises(ValueError):
        markets.open_by_liquid_hours(liquid_hours, "MET", datetime(2026, 12, 7, 10, 0))


def test_unknown_time_zone_fails_loudly():
    with pytest.raises(KeyError):
        markets.open_by_liquid_hours(LIQUID_HOURS, "Nowhere/Here", datetime(2026, 12, 7, 10, 0))
