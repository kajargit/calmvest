import pytest

from services.proposal import ProposalError, limit_price_for, plan_purchase, reason


def _plan(targets, prices, quantities=None, fx=None, amount=100.0, deviation=1.0):
    return plan_purchase(targets, quantities or {}, prices, fx or {"USD": 1.0, "EUR": 1.0}, amount, deviation)


def test_picks_most_underweight_target():
    plan = _plan({"VOO": 60.0, "QQQ": 40.0}, {"VOO": 100.0, "QQQ": 50.0}, quantities={"VOO": 1.0})
    assert plan.symbol == "QQQ"
    assert plan.quantity == 1
    assert plan.limit_price == 50.25
    assert plan.last_price == 50.0
    assert plan.current_pct == 0.0
    assert plan.gap_eur == pytest.approx(80.0)
    assert plan.skipped == []


def test_unaffordable_target_is_skipped_and_recorded():
    plan = _plan({"VOO": 60.0, "QQQ": 40.0}, {"VOO": 500.0, "QQQ": 20.0}, amount=150.0)
    assert plan.symbol == "QQQ"
    assert plan.quantity == 7
    assert [(s.symbol, s.currency, s.limit_price, s.gap_eur) for s in plan.skipped] == [("VOO", "USD", 502.5, pytest.approx(90.0))]


def test_nothing_affordable_raises_with_skipped():
    with pytest.raises(ProposalError, match="unaffordable") as error:
        _plan({"VOO": 60.0, "QQQ": 40.0}, {"VOO": 500.0, "QQQ": 400.0}, amount=150.0)
    assert [s.symbol for s in error.value.skipped] == ["VOO", "QQQ"]


def test_overweight_target_is_never_bought():
    with pytest.raises(ProposalError) as error:
        _plan({"VOO": 50.0, "QQQ": 50.0}, {"VOO": 10.0, "QQQ": 1000.0}, quantities={"VOO": 10.0}, amount=50.0)
    assert [s.symbol for s in error.value.skipped] == ["QQQ"]


def test_amount_is_converted_with_fx():
    plan = _plan({"VOO": 100.0}, {"VOO": 100.0}, fx={"USD": 0.9}, amount=200.0)
    assert plan.quantity == 2


def test_mixed_currencies_are_compared_in_eur():
    plan = _plan(
        {"VWCE.DE": 50.0, "AAPL": 50.0}, {"VWCE.DE": 100.0, "AAPL": 100.0},
        quantities={"VWCE.DE": 1.0, "AAPL": 1.0}, fx={"USD": 0.5, "EUR": 1.0}, amount=100.0,
    )
    assert (plan.symbol, plan.currency, plan.quantity) == ("AAPL", "USD", 1)
    assert plan.current_pct == pytest.approx(100 / 3)
    assert plan.gap_eur == pytest.approx(75.0)


@pytest.mark.parametrize("targets, amount, message", [({}, 100.0, "no_targets"), ({"VOO": 100.0}, 0.0, "amount_not_set")])
def test_missing_strategy_raises(targets, amount, message):
    with pytest.raises(ProposalError, match=message):
        _plan(targets, {"VOO": 100.0}, amount=amount)


@pytest.mark.parametrize("deviation, expected", [(0.0, 100.0), (1.0, 100.5), (0.4, 100.2)])
def test_limit_price_adds_half_of_allowed_deviation(deviation, expected):
    assert limit_price_for(100.0, deviation) == expected


def test_reason_is_coded_with_rounded_params():
    plan = _plan({"VOO": 60.0, "QQQ": 40.0}, {"VOO": 100.0, "QQQ": 50.0}, quantities={"VOO": 1.0})
    assert reason(plan).as_dict() == {
        "code": "underweight", "params": {"symbol": "QQQ", "current_pct": 0.0, "target_pct": 40.0, "gap_eur": 80.0},
    }
