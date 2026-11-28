from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from db import get_db
from db_models import MetalEntry, PortfolioEntry, User
from routers.auth import current_user
from routers.settings import provider_clients
from services import yfinance_service, pricing
from services.api_keys import ProviderClients
from models import PortfolioItem, PortfolioPosition
from services.messages import http_error

router = APIRouter(prefix="/portfolio", tags=["portfolio"])

ANALYSIS_CURRENCY = "EUR"


def _positions(db: Session, user: User) -> list[PortfolioEntry]:
    return list(db.scalars(select(PortfolioEntry).where(PortfolioEntry.user_id == user.id)))


def _own_position(db: Session, user: User, position_id: str) -> PortfolioEntry | None:
    return db.scalar(select(PortfolioEntry).where(
        PortfolioEntry.id == position_id, PortfolioEntry.user_id == user.id,
    ))


def _forex_rates(data: list[PortfolioEntry]) -> dict[str, float | None]:
    pairs = ((yfinance_service.native_currency(pos.ticker), pos.currency) for pos in data)
    return pricing.forex_rates((native, currency) for native, currency in pairs if native != currency)


@router.get("", response_model=list[PortfolioPosition])
def get_portfolio(
    user: User = Depends(current_user), db: Session = Depends(get_db), clients: ProviderClients = Depends(provider_clients),
):
    data = _positions(db, user)
    rates = _forex_rates(data)
    return [
        PortfolioPosition(
            id=pos.id,
            ticker=pos.ticker,
            shares=pos.shares,
            avg_price=pos.avg_price,
            currency=pos.currency,
            **pricing.valuation(pos.shares, pos.avg_price, pricing.stock_price(pos.ticker, pos.currency, rates, clients)),
        )
        for pos in data
    ]


@router.get("/analyze")
def analyze_portfolio(
    user: User = Depends(current_user), db: Session = Depends(get_db), clients: ProviderClients = Depends(provider_clients),
):
    import yfinance as yf

    positions = _positions(db, user)
    metals_data = list(db.scalars(select(MetalEntry).where(MetalEntry.user_id == user.id)))

    if not positions and not metals_data:
        raise http_error(400, "portfolio_empty")

    rates = _forex_rates(positions)
    stock_values = [
        (pos, pricing.valuation(pos.shares, pos.avg_price, pricing.stock_price(pos.ticker, pos.currency, rates, clients)))
        for pos in positions
    ]

    spots = {metal: pricing.spot_usd_oz(metal) for metal in {m.metal for m in metals_data}}
    eurusd = pricing.forex_rate("EUR", "USD") if any(m.currency == "EUR" for m in metals_data) else None
    metal_values = [
        (m, pricing.valuation(m.amount, m.avg_price, pricing.metal_price(spots[m.metal], m.unit, m.currency, eurusd)))
        for m in metals_data
    ]

    missing_symbols = [pos.ticker for pos, v in stock_values if v["current_value"] is None]
    missing_metals = [m.metal for m, v in metal_values if v["current_value"] is None]
    if missing_symbols or missing_metals:
        raise http_error(503, "analysis_price_missing", symbols=missing_symbols, metals=missing_metals)

    currencies = {pos.currency for pos in positions} | {m.currency for m in metals_data}
    to_eur = pricing.forex_rates((c, ANALYSIS_CURRENCY) for c in currencies if c != ANALYSIS_CURRENCY)
    missing_rates = sorted(c for c in currencies if pricing.convert(1.0, c, ANALYSIS_CURRENCY, to_eur) is None)
    if missing_rates:
        raise http_error(503, "analysis_fx_missing", pairs=[f"{c}→{ANALYSIS_CURRENCY}" for c in missing_rates])

    def in_eur(value: dict, currency: str) -> dict:
        return {
            "current_value": pricing.convert(value["current_value"], currency, ANALYSIS_CURRENCY, to_eur),
            "cost_basis": pricing.convert(value["cost_basis"], currency, ANALYSIS_CURRENCY, to_eur),
            "pnl": pricing.convert(value["pnl"], currency, ANALYSIS_CURRENCY, to_eur),
            "pnl_percent": value["pnl_percent"],
            "currency": ANALYSIS_CURRENCY,
        }

    enriched = []
    for pos, value in stock_values:
        try:
            info = yf.Ticker(pos.ticker).info
            sector = info.get("sector") or info.get("industry")
        except Exception:
            sector = None
        enriched.append({
            "type": "stock",
            "ticker": pos.ticker,
            "sector": sector,
            **in_eur(value, pos.currency),
        })

    for m, value in metal_values:
        enriched.append({
            "type": "metal",
            "name": _metal_name(m.metal, user.language),
            "amount": m.amount,
            "unit": m.unit,
            **in_eur(value, m.currency),
        })

    claude = clients.claude
    try:
        result = claude.analyze_portfolio(enriched, user.language)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


METAL_NAMES = {"et": {"gold": "Kuld", "silver": "Hõbe"}, "en": {"gold": "Gold", "silver": "Silver"}}


def _metal_name(metal: str, language: str) -> str:
    return METAL_NAMES[language][metal]


@router.get("/forex")
def get_forex(user: User = Depends(current_user)):
    return pricing.forex_rates([("EUR", "USD"), ("GBP", "USD"), ("GBP", "EUR")])

@router.post("")
def add_position(item: PortfolioItem, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.add(PortfolioEntry(
        user_id=user.id,
        ticker=yfinance_service.normalize_ticker(item.ticker),
        shares=item.shares,
        avg_price=item.avg_price,
        currency=item.currency,
    ))
    db.commit()
    return {"ok": True}


@router.put("/{position_id}")
def update_position(
    position_id: str, item: PortfolioItem,
    user: User = Depends(current_user), db: Session = Depends(get_db),
):
    pos = _own_position(db, user, position_id)
    if pos is None:
        raise http_error(404, "position_not_found")
    pos.ticker = yfinance_service.normalize_ticker(item.ticker)
    pos.shares = item.shares
    pos.avg_price = item.avg_price
    pos.currency = item.currency
    db.commit()
    return {"ok": True}


@router.delete("/{position_id}")
def remove_position(position_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(delete(PortfolioEntry).where(
        PortfolioEntry.id == position_id, PortfolioEntry.user_id == user.id,
    ))
    db.commit()
    return {"ok": True}
