import math
from dataclasses import dataclass, field

from services import markets
from services.messages import Message, message

PCT = 100.0


@dataclass(frozen=True)
class SkippedTarget:
    symbol: str
    currency: str
    limit_price: float
    gap_eur: float


@dataclass(frozen=True)
class PurchasePlan:
    symbol: str
    currency: str
    quantity: int
    limit_price: float
    last_price: float
    current_pct: float
    target_pct: float
    gap_eur: float
    skipped: list[SkippedTarget] = field(default_factory=list)


class ProposalError(Exception):
    def __init__(self, code: str, skipped: list[SkippedTarget] | None = None, **params):
        super().__init__(code)
        self.message = Message(code, params)
        self.skipped = skipped or []


def limit_price_for(last_price: float, max_deviation_pct: float) -> float:
    return round(last_price * (1 + max_deviation_pct / 2 / PCT), 2)


def require_strategy(targets: dict[str, float], amount_eur: float) -> None:
    if not targets:
        raise ProposalError("no_targets")
    if amount_eur <= 0:
        raise ProposalError("amount_not_set")


def plan_purchase(
    targets: dict[str, float],
    quantities: dict[str, float],
    prices: dict[str, float],
    fx_to_eur: dict[str, float],
    amount_eur: float,
    max_deviation_pct: float,
) -> PurchasePlan:
    require_strategy(targets, amount_eur)
    currencies = {symbol: markets.market_for(symbol).currency for symbol in targets}
    rates = {symbol: fx_to_eur[currencies[symbol]] for symbol in targets}
    values = {symbol: quantities.get(symbol, 0.0) * prices[symbol] * rates[symbol] for symbol in targets}
    current_total = sum(values.values())
    total_after = current_total + amount_eur
    gaps = {symbol: targets[symbol] / PCT * total_after - values[symbol] for symbol in targets}

    skipped: list[SkippedTarget] = []
    for symbol in sorted((s for s in targets if gaps[s] > 0), key=lambda s: gaps[s], reverse=True):
        limit_price = limit_price_for(prices[symbol], max_deviation_pct)
        quantity = math.floor(amount_eur / (limit_price * rates[symbol]))
        if quantity < 1:
            skipped.append(SkippedTarget(symbol=symbol, currency=currencies[symbol], limit_price=limit_price, gap_eur=gaps[symbol]))
            continue
        return PurchasePlan(
            symbol=symbol,
            currency=currencies[symbol],
            quantity=quantity,
            limit_price=limit_price,
            last_price=prices[symbol],
            current_pct=values[symbol] / current_total * PCT if current_total else 0.0,
            target_pct=targets[symbol],
            gap_eur=gaps[symbol],
            skipped=skipped,
        )
    raise ProposalError("unaffordable", skipped, amount_eur=amount_eur)


def reason(plan: PurchasePlan) -> Message:
    return message(
        "underweight", symbol=plan.symbol, current_pct=round(plan.current_pct, 1),
        target_pct=round(plan.target_pct, 1), gap_eur=round(plan.gap_eur, 2),
    )
