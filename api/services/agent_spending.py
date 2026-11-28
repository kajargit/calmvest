from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Protocol

UNFILLED_FINAL_STATUSES = frozenset({"Cancelled", "ApiCancelled", "Inactive", "ValidationError", "Error"})


class OrderLike(Protocol):
    created_at: datetime
    status: str
    quantity: int
    filled_quantity: float
    limit_price: float
    fx_to_eur: float


@dataclass(frozen=True)
class Spending:
    this_month_eur: float
    total_eur: float
    trades_today: int


def committed_quantity(order: OrderLike) -> float:
    return order.filled_quantity if order.status in UNFILLED_FINAL_STATUSES else float(order.quantity)


def committed_eur(order: OrderLike) -> float:
    return committed_quantity(order) * order.limit_price * order.fx_to_eur


def spending(orders: Iterable[OrderLike], now: datetime) -> Spending:
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month = total = 0.0
    today = 0
    for order in orders:
        amount = committed_eur(order)
        total += amount
        if order.created_at >= month_start:
            month += amount
        if order.created_at >= day_start and committed_quantity(order) > 0:
            today += 1
    return Spending(this_month_eur=month, total_eur=total, trades_today=today)
