import math

from services import markets
from services.messages import CodedError

TOTAL_PCT = 100.0
PCT_TOLERANCE = 0.01


class StrategyError(CodedError):
    pass


def normalize_targets(targets: list[tuple[str, float]]) -> dict[str, float]:
    result: dict[str, float] = {}
    for raw_symbol, pct in targets:
        symbol = raw_symbol.strip().upper()
        if not markets.valid_symbol(symbol):
            raise StrategyError("invalid_symbol", symbol=raw_symbol.strip())
        if symbol in result:
            raise StrategyError("duplicate_symbol", symbol=symbol)
        if not math.isfinite(pct) or pct <= 0 or pct > TOTAL_PCT:
            raise StrategyError("invalid_target_pct", symbol=symbol)
        result[symbol] = pct
    total = sum(result.values())
    if result and abs(total - TOTAL_PCT) > PCT_TOLERANCE:
        raise StrategyError("targets_total", total_pct=round(total, 2))
    return result


def validate_amount(amount: float, trade_max_eur: float) -> None:
    if not math.isfinite(amount) or amount < 0:
        raise StrategyError("invalid_amount")
    if amount > trade_max_eur:
        raise StrategyError("amount_above_trade_max", limit_eur=trade_max_eur)
