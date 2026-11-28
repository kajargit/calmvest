import re
from dataclasses import dataclass
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

XETRA_SUFFIX = ".DE"
LIQUID_HOURS_FORMAT = "%Y%m%d:%H%M"
CLOSED_MARKER = ":CLOSED"
KID_BLOCKED_STOCK_TYPES = frozenset({"ETF"})


@dataclass(frozen=True)
class Market:
    name: str
    currency: str
    exchanges: tuple[str, ...]
    symbol_pattern: re.Pattern
    timezone: str
    opens: time
    closes: time


US = Market(
    name="USA", currency="USD", exchanges=("NYSE", "NASDAQ", "ARCA", "AMEX", "BATS"),
    symbol_pattern=re.compile(r"[A-Z]{1,5}(\.[A-Z])?"),
    timezone="America/New_York", opens=time(9, 30), closes=time(16, 0),
)
XETRA = Market(
    name="Xetra", currency="EUR", exchanges=("IBIS", "IBIS2"),
    symbol_pattern=re.compile(r"[A-Z0-9]{2,6}\.DE"),
    timezone="Europe/Berlin", opens=time(9, 0), closes=time(17, 30),
)
MARKETS = (US, XETRA)


def market_for(symbol: str) -> Market:
    return XETRA if symbol.endswith(XETRA_SUFFIX) else US


def valid_symbol(symbol: str) -> bool:
    return market_for(symbol).symbol_pattern.fullmatch(symbol) is not None


def ib_symbol(symbol: str) -> str:
    return symbol.removesuffix(XETRA_SUFFIX)


def app_symbol(ib_symbol: str, currency: str) -> str | None:
    if currency == US.currency:
        return ib_symbol
    if currency == XETRA.currency:
        return ib_symbol + XETRA_SUFFIX
    return None


def kid_blocked(currency: str, stock_type: str) -> bool:
    return currency == US.currency and stock_type in KID_BLOCKED_STOCK_TYPES


def _local(now_utc: datetime, zone: str) -> datetime:
    return now_utc.replace(tzinfo=UTC).astimezone(ZoneInfo(zone)).replace(tzinfo=None)


def in_trading_window(market: Market, now_utc: datetime) -> bool:
    local = _local(now_utc, market.timezone)
    return local.weekday() < 5 and market.opens <= local.time() < market.closes


def open_by_liquid_hours(liquid_hours: str, time_zone_id: str, now_utc: datetime) -> bool:
    segments = [s for s in liquid_hours.split(";") if s]
    if not segments:
        raise ValueError("liquidHours is empty")
    local = _local(now_utc, time_zone_id)
    for segment in segments:
        start, separator, end = segment.partition("-")
        if not separator:
            if not segment.endswith(CLOSED_MARKER):
                raise ValueError(f"Unexpected liquidHours segment: {segment!r}")
            continue
        if datetime.strptime(start, LIQUID_HOURS_FORMAT) <= local < datetime.strptime(end, LIQUID_HOURS_FORMAT):
            return True
    return False
