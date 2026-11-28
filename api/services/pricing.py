import logging
from collections.abc import Iterable

import yfinance as yf

from services import yfinance_service
from services.api_keys import ProviderClients

logger = logging.getLogger(__name__)

OZ_TO_G = 31.1035
METAL_SYMBOLS = {"gold": "GC=F", "silver": "SI=F"}


def forex_rate(from_currency: str, to_currency: str) -> float | None:
    try:
        rate = yfinance_service.get_forex_rate(from_currency, to_currency)
    except Exception:
        logger.warning("Kurss %s%s: päring ebaõnnestus", from_currency, to_currency, exc_info=True)
        return None
    if not rate or rate <= 0:
        logger.warning("Kurss %s%s puudub", from_currency, to_currency)
        return None
    return rate


def forex_rates(pairs: Iterable[tuple[str, str]]) -> dict[str, float | None]:
    return {f"{a}{b}": forex_rate(a, b) for a, b in set(pairs)}


def convert(amount: float, from_currency: str, to_currency: str, rates: dict[str, float | None]) -> float | None:
    if from_currency == to_currency:
        return amount
    rate = rates.get(f"{from_currency}{to_currency}")
    if rate:
        return amount * rate
    inverse = rates.get(f"{to_currency}{from_currency}")
    if inverse:
        return amount / inverse
    return None


def stock_price(ticker: str, currency: str, rates: dict[str, float | None], clients: ProviderClients) -> float | None:
    service = yfinance_service if yfinance_service.is_yfinance(ticker) else clients.finnhub
    try:
        quote = service.get_quote(ticker)
    except Exception:
        logger.warning("Hind %s: päring ebaõnnestus", ticker, exc_info=True)
        return None
    if not quote.current_price or quote.current_price <= 0:
        logger.warning("Hind %s puudub", ticker)
        return None
    native = yfinance_service.native_currency(ticker)
    price = convert(quote.current_price, native, currency, rates)
    if price is None:
        logger.warning("Hind %s: kurss %s→%s puudub", ticker, native, currency)
    return price


def spot_usd_oz(metal: str) -> float | None:
    try:
        price = yf.Ticker(METAL_SYMBOLS[metal]).fast_info.last_price
    except Exception:
        logger.warning("Spot-hind %s: päring ebaõnnestus", metal, exc_info=True)
        return None
    if not price or price <= 0:
        logger.warning("Spot-hind %s puudub", metal)
        return None
    return float(price)


def metal_price(spot: float | None, unit: str, currency: str, eurusd: float | None) -> float | None:
    if spot is None:
        return None
    per_unit = spot if unit == "oz" else spot / OZ_TO_G
    if currency == "USD":
        return per_unit
    if currency == "EUR" and eurusd:
        return per_unit / eurusd
    return None


def valuation(quantity: float, avg_price: float, price: float | None) -> dict[str, float | None]:
    cost_basis = quantity * avg_price
    if price is None:
        return {"current_price": None, "current_value": None, "cost_basis": cost_basis, "pnl": None, "pnl_percent": None}
    current_value = quantity * price
    pnl = current_value - cost_basis
    return {
        "current_price": price,
        "current_value": current_value,
        "cost_basis": cost_basis,
        "pnl": pnl,
        "pnl_percent": pnl / cost_basis * 100 if cost_basis > 0 else None,
    }
