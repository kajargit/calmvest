import time
from fastapi import APIRouter, Depends
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from db import get_db
from db_models import User, WatchlistEntry
from routers.auth import current_user
from services import finnhub_service, yfinance_service
from models import WatchlistItem, StockQuote, Dividend, EarningsEvent

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


def _tickers(db: Session, user: User) -> list[str]:
    return list(db.scalars(
        select(WatchlistEntry.ticker)
        .where(WatchlistEntry.user_id == user.id)
        .order_by(WatchlistEntry.id)
    ))


def _svc(ticker: str):
    return yfinance_service if yfinance_service.is_yfinance(ticker) else finnhub_service


@router.get("", response_model=list[StockQuote])
def get_watchlist(user: User = Depends(current_user), db: Session = Depends(get_db)):
    quotes = []
    for ticker in _tickers(db, user):
        try:
            quotes.append(_svc(ticker).get_quote(ticker))
        except Exception:
            pass
    return quotes


@router.post("")
def add_to_watchlist(item: WatchlistItem, user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticker = yfinance_service.normalize_ticker(item.ticker)
    if ticker not in _tickers(db, user):
        db.add(WatchlistEntry(user_id=user.id, ticker=ticker))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return {"watchlist": _tickers(db, user)}


@router.get("/dividends", response_model=list[Dividend])
def get_watchlist_dividends(user: User = Depends(current_user), db: Session = Depends(get_db)):
    all_dividends = []
    for ticker in _tickers(db, user):
        all_dividends.extend(_svc(ticker).get_dividends(ticker, years=1))
    return sorted(all_dividends, key=lambda d: d.ex_date, reverse=True)


@router.get("/earnings", response_model=list[EarningsEvent])
def get_watchlist_earnings(user: User = Depends(current_user), db: Session = Depends(get_db)):
    today = time.strftime("%Y-%m-%d")
    all_earnings = []
    for ticker in _tickers(db, user):
        if not yfinance_service.is_yfinance(ticker):
            all_earnings.extend(finnhub_service.get_earnings(ticker))
    upcoming = [e for e in all_earnings if e.date >= today]
    return sorted(upcoming, key=lambda e: e.date)


@router.get("/news")
def get_watchlist_news(user: User = Depends(current_user), db: Session = Depends(get_db)):
    items = []
    for ticker in _tickers(db, user):
        try:
            news = _svc(ticker).get_news(ticker, days=3)
            for n in news[:4]:
                items.append({
                    "ticker": ticker,
                    "headline": n.headline,
                    "summary": n.summary,
                    "url": n.url,
                    "source": n.source,
                    "datetime": n.datetime,
                })
        except Exception:
            pass
    return sorted(items, key=lambda x: x["datetime"], reverse=True)


@router.delete("/{ticker}")
def remove_from_watchlist(ticker: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(delete(WatchlistEntry).where(
        WatchlistEntry.user_id == user.id,
        func.upper(WatchlistEntry.ticker) == ticker.upper(),
    ))
    db.commit()
    return {"watchlist": _tickers(db, user)}
