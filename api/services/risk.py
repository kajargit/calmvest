import math
from dataclasses import dataclass, field

from services import markets
from services.agent_limits import LimitCaps

ALLOWED_SIDE = "BUY"
ALLOWED_ORDER_TYPE = "LMT"
ALLOWED_SEC_TYPE = "STK"


@dataclass(frozen=True)
class ProposedOrder:
    symbol: str
    sec_type: str
    currency: str
    primary_exchange: str
    stock_type: str
    side: str
    order_type: str
    quantity: float
    limit_price: float


@dataclass(frozen=True)
class RiskLimits:
    kill_switch: bool
    budget_total_eur: float
    monthly_max_eur: float
    trade_max_eur: float
    max_position_pct: float
    max_trades_per_day: int
    max_price_deviation_pct: float


@dataclass(frozen=True)
class RiskContext:
    last_price: float | None
    fx_to_eur: float | None
    spent_this_month_eur: float
    spent_total_eur: float
    position_value_eur: float
    trades_today: int
    market_open: bool


@dataclass(frozen=True)
class Violation:
    code: str
    params: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"code": self.code, "params": self.params}


@dataclass(frozen=True)
class RiskResult:
    order_value_eur: float | None
    violations: list[Violation] = field(default_factory=list)

    @property
    def approved(self) -> bool:
        return not self.violations


def effective_limits(settings, caps: LimitCaps) -> RiskLimits:
    return RiskLimits(
        kill_switch=settings.kill_switch,
        budget_total_eur=min(settings.budget_total_eur, caps.total_eur),
        monthly_max_eur=min(settings.monthly_max_eur, caps.monthly_eur),
        trade_max_eur=min(settings.trade_max_eur, caps.trade_eur),
        max_position_pct=settings.max_position_pct,
        max_trades_per_day=settings.max_trades_per_day,
        max_price_deviation_pct=settings.max_price_deviation_pct,
    )


def _limits_configured(limits: RiskLimits) -> bool:
    return all(value > 0 for value in (
        limits.budget_total_eur, limits.monthly_max_eur, limits.trade_max_eur,
        limits.max_position_pct, limits.max_trades_per_day, limits.max_price_deviation_pct,
    ))


def _valid_number(value: float) -> bool:
    return math.isfinite(value) and value > 0


def _money(amount: float) -> float:
    return round(amount, 2)


def check_order(order: ProposedOrder, limits: RiskLimits, context: RiskContext) -> RiskResult:
    violations: list[Violation] = []

    def fail(code: str, **params) -> None:
        violations.append(Violation(code, params))

    if limits.kill_switch:
        fail("kill_switch")
    if not _limits_configured(limits):
        fail("limits_not_set")
    if order.side != ALLOWED_SIDE:
        fail("side")
    if order.order_type != ALLOWED_ORDER_TYPE:
        fail("order_type")
    if order.sec_type != ALLOWED_SEC_TYPE:
        fail("sec_type")
    market = markets.market_for(order.symbol)
    if order.currency != market.currency or order.primary_exchange not in market.exchanges:
        fail("market")
    if markets.kid_blocked(order.currency, order.stock_type):
        fail("kid")
    if not context.market_open:
        fail("market_closed")

    valid_quantity = _valid_number(order.quantity) and float(order.quantity).is_integer()
    if not valid_quantity:
        fail("quantity")
    valid_price = _valid_number(order.limit_price)
    if not valid_price:
        fail("limit_price")

    if context.last_price is None or not _valid_number(context.last_price):
        fail("last_price_missing")
    elif valid_price and limits.max_price_deviation_pct > 0:
        deviation = abs(order.limit_price - context.last_price) / context.last_price * 100
        if deviation > limits.max_price_deviation_pct:
            fail("price_deviation", deviation_pct=round(deviation, 2), limit_pct=limits.max_price_deviation_pct)

    if limits.max_trades_per_day > 0 and context.trades_today >= limits.max_trades_per_day:
        fail("trades_per_day", limit=limits.max_trades_per_day)

    order_value_eur = None
    if context.fx_to_eur is None or not _valid_number(context.fx_to_eur):
        fail("fx_missing", currency=order.currency)
    elif valid_quantity and valid_price:
        order_value_eur = order.quantity * order.limit_price * context.fx_to_eur
        if limits.trade_max_eur > 0 and order_value_eur > limits.trade_max_eur:
            fail("trade_max", amount_eur=_money(order_value_eur), limit_eur=limits.trade_max_eur)
        if limits.monthly_max_eur > 0 and context.spent_this_month_eur + order_value_eur > limits.monthly_max_eur:
            left = max(limits.monthly_max_eur - context.spent_this_month_eur, 0)
            fail("monthly_max", left_eur=_money(left), amount_eur=_money(order_value_eur))
        if limits.budget_total_eur > 0 and context.spent_total_eur + order_value_eur > limits.budget_total_eur:
            left = max(limits.budget_total_eur - context.spent_total_eur, 0)
            fail("budget_total", left_eur=_money(left), amount_eur=_money(order_value_eur))
        if limits.budget_total_eur > 0 and limits.max_position_pct > 0:
            share = (context.position_value_eur + order_value_eur) / limits.budget_total_eur * 100
            if share > limits.max_position_pct:
                fail("position_pct", symbol=order.symbol, share_pct=round(share, 1), limit_pct=limits.max_position_pct)

    return RiskResult(order_value_eur=order_value_eur, violations=violations)
