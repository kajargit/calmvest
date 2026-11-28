from fastapi import APIRouter, Depends, HTTPException, Query
from db_models import User
from routers.auth import current_user
from services import finnhub_service, claude_service, yfinance_service
from models import StockQuote, CompanyProfile, KeyMetrics, InsiderTransaction, Dividend, EarningsEvent, PriceTarget
from services.messages import http_error

router = APIRouter(prefix="/stocks", tags=["stocks"])

_norm = yfinance_service.normalize_ticker


def _svc(ticker: str):
    return yfinance_service if yfinance_service.is_yfinance(ticker) else finnhub_service


@router.get("/{ticker}/profile", response_model=CompanyProfile)
def get_profile(ticker: str):
    try:
        return _svc(ticker).get_profile(_norm(ticker))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/metrics", response_model=KeyMetrics)
def get_metrics(ticker: str):
    return _svc(ticker).get_metrics(_norm(ticker))


@router.get("/{ticker}/dividends", response_model=list[Dividend])
def get_dividends(ticker: str):
    return _svc(ticker).get_dividends(_norm(ticker))


@router.get("/{ticker}/insider", response_model=list[InsiderTransaction])
def get_insider(ticker: str):
    if yfinance_service.is_yfinance(ticker):
        return []
    return finnhub_service.get_insider_transactions(_norm(ticker))


@router.get("/{ticker}/earnings", response_model=list[EarningsEvent])
def get_earnings(ticker: str):
    if yfinance_service.is_yfinance(ticker):
        return []
    return finnhub_service.get_earnings(_norm(ticker))


@router.get("/{ticker}/movement")
def get_movement(ticker: str, user: User = Depends(current_user)):
    try:
        ticker = _norm(ticker)
        svc = _svc(ticker)
        quote = svc.get_quote(ticker)
        news = svc.get_news(ticker, days=1)
        explanation = claude_service.explain_movement(ticker, quote.change_percent, news, user.language)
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
):
    try:
        explanation = claude_service.explain_metric(_norm(ticker), metric, value, user.language)
        return {"explanation": explanation}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/quote", response_model=StockQuote)
def get_quote(ticker: str):
    try:
        return _svc(ticker).get_quote(_norm(ticker))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
