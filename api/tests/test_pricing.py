import pytest

from services import pricing


def test_convert_same_currency_returns_amount():
    assert pricing.convert(10.0, "USD", "USD", {}) == 10.0


def test_convert_uses_direct_rate():
    assert pricing.convert(10.0, "USD", "EUR", {"USDEUR": 0.5}) == 5.0


def test_convert_uses_inverse_rate():
    assert pricing.convert(10.0, "USD", "EUR", {"EURUSD": 2.0}) == 5.0


def test_convert_without_rate_returns_none():
    assert pricing.convert(10.0, "USD", "EUR", {"USDEUR": None}) is None


def test_metal_price_per_gram():
    assert pricing.metal_price(pricing.OZ_TO_G, "g", "USD", None) == pytest.approx(1.0)


def test_metal_price_eur_without_rate_is_none():
    assert pricing.metal_price(2000.0, "oz", "EUR", None) is None


def test_metal_price_unknown_currency_is_none():
    assert pricing.metal_price(2000.0, "oz", "GBP", 1.1) is None


def test_metal_price_without_spot_is_none():
    assert pricing.metal_price(None, "oz", "USD", None) is None


def test_valuation_with_price():
    assert pricing.valuation(2.0, 5.0, 10.0) == {
        "current_price": 10.0, "current_value": 20.0, "cost_basis": 10.0, "pnl": 10.0, "pnl_percent": 100.0,
    }


def test_valuation_without_price_keeps_cost_basis():
    assert pricing.valuation(2.0, 5.0, None) == {
        "current_price": None, "current_value": None, "cost_basis": 10.0, "pnl": None, "pnl_percent": None,
    }


def test_valuation_zero_cost_has_no_percent():
    assert pricing.valuation(1.0, 0.0, 10.0)["pnl_percent"] is None
