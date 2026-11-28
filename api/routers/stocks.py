from fastapi import APIRouter, Depends, HTTPException, Query
from db_models import User
from routers.auth import current_user
from routers.settings import provider_clients
from services import yfinance_service
from services.api_keys import ProviderClients
from models import StockQuote, CompanyProfile, KeyMetrics, InsiderTransaction, Dividend, EarningsEvent, PriceTarget
from services.messages import http_error

router = APIRouter(prefix="/stocks", tags=["stocks"])

_norm = yfinance_service.normalize_ticker


def _svc(ticker: str, clients: ProviderClients):
    return yfinance_service if yfinance_service.is_yfinance(ticker) else clients.finnhub


@router.get("/{ticker}/profile", response_model=CompanyProfile)
def get_profile(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    svc = _svc(ticker, clients)
    try:
        return svc.get_profile(_norm(ticker))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/metrics", response_model=KeyMetrics)
def get_metrics(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    return _svc(ticker, clients).get_metrics(_norm(ticker))


@router.get("/{ticker}/dividends", response_model=list[Dividend])
def get_dividends(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    return _svc(ticker, clients).get_dividends(_norm(ticker))


@router.get("/{ticker}/insider", response_model=list[InsiderTransaction])
def get_insider(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    if yfinance_service.is_yfinance(ticker):
        return []
    return clients.finnhub.get_insider_transactions(_norm(ticker))


@router.get("/{ticker}/earnings", response_model=list[EarningsEvent])
def get_earnings(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    if yfinance_service.is_yfinance(ticker):
        return []
    return clients.finnhub.get_earnings(_norm(ticker))


@router.get("/{ticker}/movement")
def get_movement(ticker: str, user: User = Depends(current_user), clients: ProviderClients = Depends(provider_clients)):
    ticker = _norm(ticker)
    svc = _svc(ticker, clients)
    claude = clients.claude
    try:
        quote = svc.get_quote(ticker)
        news = svc.get_news(ticker, days=1)
        explanation = claude.explain_movement(ticker, quote.change_percent, news, user.language)
        return {"explanation": explanation, "change_percent": quote.change_percent}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/price-target", response_model=PriceTarget)
def get_price_target(ticker: str):
    result = yfinance_service.get_price_target(_norm(ticker))
    if not result:
        raise http_error(404, "price_target_not_found")
    return result


@router.get("/{ticker}/explain-metric")
def explain_metric(
    ticker: str, metric: str = Query(min_length=1), value: str = Query(min_length=1), user: User = Depends(current_user),
    clients: ProviderClients = Depends(provider_clients),
):
    claude = clients.claude
    try:
        explanation = claude.explain_metric(_norm(ticker), metric, value, user.language)
        return {"explanation": explanation}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/quote", response_model=StockQuote)
def get_quote(ticker: str, clients: ProviderClients = Depends(provider_clients)):
    svc = _svc(ticker, clients)
    try:
        return svc.get_quote(_norm(ticker))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
