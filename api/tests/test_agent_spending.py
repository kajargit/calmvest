from datetime import datetime
from types import SimpleNamespace

from services.agent_spending import committed_eur, spending

NOW = datetime(2026, 11, 27, 15, 0)


def _order(status="Submitted", quantity=2, filled=0.0, created_at=NOW, limit_price=100.0, fx_to_eur=0.9):
    return SimpleNamespace(
        status=status, quantity=quantity, filled_quantity=filled, created_at=created_at,
        limit_price=limit_price, fx_to_eur=fx_to_eur,
    )


def test_open_order_reserves_full_quantity():
    assert committed_eur(_order()) == 180.0


def test_cancelled_order_counts_only_filled_part():
    assert committed_eur(_order(status="Cancelled", filled=1.0)) == 90.0
    assert committed_eur(_order(status="Error")) == 0.0


def test_spending_splits_month_total_and_today():
    orders = [
        _order(),
        _order(created_at=datetime(2026, 11, 3)),
        _order(created_at=datetime(2026, 10, 31, 23, 59)),
        _order(status="Inactive"),
    ]
    result = spending(orders, NOW)
    assert result.total_eur == 540.0
    assert result.this_month_eur == 360.0
    assert result.trades_today == 1


def test_no_orders_means_nothing_spent():
    result = spending([], NOW)
    assert (result.this_month_eur, result.total_eur, result.trades_today) == (0.0, 0.0, 0)
