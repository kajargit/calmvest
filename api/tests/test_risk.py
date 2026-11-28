from dataclasses import replace
from types import SimpleNamespace

import pytest

from services.agent_limits import LimitCaps
from services.risk import ProposedOrder, RiskContext, RiskLimits, check_order, effective_limits

ORDER = ProposedOrder(
    symbol="AAPL", sec_type="STK", currency="USD", primary_exchange="NASDAQ", stock_type="COMMON",
    side="BUY", order_type="LMT", quantity=2, limit_price=100.0,
)
XETRA_ORDER = replace(ORDER, symbol="VWCE.DE", currency="EUR", primary_exchange="IBIS", stock_type="ETF")
LIMITS = RiskLimits(
    kill_switch=False, budget_total_eur=10000.0, monthly_max_eur=1000.0, trade_max_eur=500.0,
    max_position_pct=40.0, max_trades_per_day=3, max_price_deviation_pct=1.0,
)
CONTEXT = RiskContext(
    last_price=100.0, fx_to_eur=0.9, spent_this_month_eur=0.0, spent_total_eur=0.0,
    position_value_eur=0.0, trades_today=0, market_open=True,
)


def _codes(order=ORDER, limits=LIMITS, context=CONTEXT) -> list[str]:
    return [v.code for v in check_order(order, limits, context).violations]


def test_valid_order_is_approved():
    result = check_order(ORDER, LIMITS, CONTEXT)
    assert result.approved
    assert result.order_value_eur == pytest.approx(180.0)


def test_kill_switch_blocks():
    assert _codes(limits=replace(LIMITS, kill_switch=True)) == ["kill_switch"]


@pytest.mark.parametrize("field", [
    "budget_total_eur", "monthly_max_eur", "trade_max_eur",
    "max_position_pct", "max_trades_per_day", "max_price_deviation_pct",
])
def test_unset_limit_blocks(field):
    assert "limits_not_set" in _codes(limits=replace(LIMITS, **{field: 0}))


@pytest.mark.parametrize("change, code", [
    ({"side": "SELL"}, "side"),
    ({"order_type": "MKT"}, "order_type"),
    ({"sec_type": "OPT"}, "sec_type"),
    ({"currency": "EUR"}, "market"),
    ({"primary_exchange": "IBIS"}, "market"),
    ({"symbol": "VWCE.DE"}, "market"),
    ({"stock_type": "ETF"}, "kid"),
    ({"quantity": 0}, "quantity"),
    ({"quantity": 1.5}, "quantity"),
    ({"quantity": float("nan")}, "quantity"),
    ({"limit_price": 0.0}, "limit_price"),
    ({"limit_price": float("inf")}, "limit_price"),
])
def test_fixed_rules_block(change, code):
    assert code in _codes(order=replace(ORDER, **change))


def test_xetra_etf_in_eur_is_approved():
    result = check_order(XETRA_ORDER, LIMITS, replace(CONTEXT, fx_to_eur=1.0))
    assert result.approved
    assert result.order_value_eur == pytest.approx(200.0)


@pytest.mark.parametrize("change, codes", [
    ({"currency": "USD"}, ["market", "kid"]),
    ({"primary_exchange": "NYSE"}, ["market"]),
])
def test_xetra_order_must_stay_on_xetra(change, codes):
    assert _codes(order=replace(XETRA_ORDER, **change), context=replace(CONTEXT, fx_to_eur=1.0)) == codes


def test_us_etf_is_reported_as_kid_violation():
    [violation] = check_order(replace(ORDER, stock_type="ETF"), LIMITS, CONTEXT).violations
    assert violation.as_dict() == {"code": "kid", "params": {}}


def test_market_closed_blocks():
    assert _codes(context=replace(CONTEXT, market_open=False)) == ["market_closed"]


@pytest.mark.parametrize("last_price", [None, 0.0, float("nan")])
def test_missing_last_price_blocks(last_price):
    assert "last_price_missing" in _codes(context=replace(CONTEXT, last_price=last_price))


def test_price_deviation_within_limit_passes():
    assert _codes(order=replace(ORDER, limit_price=100.9)) == []


def test_price_deviation_over_limit_blocks():
    result = check_order(replace(ORDER, limit_price=101.5), LIMITS, CONTEXT)
    assert [v.code for v in result.violations] == ["price_deviation"]
    assert result.violations[0].params == {"deviation_pct": 1.5, "limit_pct": 1.0}


@pytest.mark.parametrize("fx_to_eur", [None, 0.0])
def test_missing_fx_blocks_and_skips_amount_checks(fx_to_eur):
    result = check_order(ORDER, LIMITS, replace(CONTEXT, fx_to_eur=fx_to_eur))
    assert [v.code for v in result.violations] == ["fx_missing"]
    assert result.violations[0].params == {"currency": "USD"}
    assert result.order_value_eur is None


def test_trade_max_blocks():
    assert _codes(order=replace(ORDER, quantity=3, limit_price=200.0), context=replace(CONTEXT, last_price=200.0)) == ["trade_max"]


def test_trade_exactly_at_limit_passes():
    order = replace(ORDER, quantity=5, limit_price=100.0)
    assert _codes(order=order, limits=replace(LIMITS, trade_max_eur=450.0)) == []


def test_monthly_max_blocks():
    result = check_order(ORDER, LIMITS, replace(CONTEXT, spent_this_month_eur=900.0))
    assert [v.code for v in result.violations] == ["monthly_max"]
    assert result.violations[0].params == {"left_eur": 100.0, "amount_eur": 180.0}


def test_budget_total_blocks():
    assert _codes(context=replace(CONTEXT, spent_total_eur=9900.0)) == ["budget_total"]


def test_position_share_blocks():
    assert _codes(context=replace(CONTEXT, position_value_eur=3900.0)) == ["position_pct"]


def test_position_share_within_limit_passes():
    assert _codes(context=replace(CONTEXT, position_value_eur=3800.0)) == []


def test_trades_per_day_blocks_when_full():
    assert _codes(context=replace(CONTEXT, trades_today=3)) == ["trades_per_day"]


def test_trades_per_day_allows_last_one():
    assert _codes(context=replace(CONTEXT, trades_today=2)) == []


def test_all_violations_reported_together():
    order = replace(ORDER, side="SELL", order_type="MKT")
    codes = _codes(order=order, limits=replace(LIMITS, kill_switch=True), context=replace(CONTEXT, market_open=False))
    assert {"kill_switch", "side", "order_type", "market_closed"} <= set(codes)


def test_effective_limits_cap_settings_with_env():
    settings = SimpleNamespace(
        kill_switch=False, budget_total_eur=50000.0, monthly_max_eur=5000.0, trade_max_eur=100.0,
        max_position_pct=40.0, max_trades_per_day=3, max_price_deviation_pct=1.0,
    )
    limits = effective_limits(settings, LimitCaps(total_eur=10000.0, monthly_eur=1000.0, trade_eur=500.0))
    assert (limits.budget_total_eur, limits.monthly_max_eur, limits.trade_max_eur) == (10000.0, 1000.0, 100.0)
