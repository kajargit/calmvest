import math
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class LimitCaps:
    total_eur: float
    monthly_eur: float
    trade_eur: float


def _required_positive(name: str) -> float:
    raw = os.environ.get(name)
    if not raw:
        raise RuntimeError(f"{name} environment variable is not set")
    try:
        value = float(raw)
    except ValueError:
        raise RuntimeError(f"{name} must be a number, got {raw!r}") from None
    if not math.isfinite(value) or value <= 0:
        raise RuntimeError(f"{name} must be a positive number, got {raw!r}")
    return value


def limit_caps() -> LimitCaps:
    caps = LimitCaps(
        total_eur=_required_positive("AGENT_MAX_TOTAL_EUR"),
        monthly_eur=_required_positive("AGENT_MAX_MONTHLY_EUR"),
        trade_eur=_required_positive("AGENT_MAX_TRADE_EUR"),
    )
    if caps.trade_eur > caps.monthly_eur or caps.monthly_eur > caps.total_eur:
        raise RuntimeError("Agent caps must satisfy AGENT_MAX_TRADE_EUR <= AGENT_MAX_MONTHLY_EUR <= AGENT_MAX_TOTAL_EUR")
    return caps
