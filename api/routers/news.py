from fastapi import APIRouter, Depends, HTTPException
from db_models import User
from routers.auth import current_user
from routers.settings import provider_clients
from services import yfinance_service
from services.api_keys import ProviderClients
from models import NewsWithAnalysis

router = APIRouter(prefix="/stocks", tags=["news"])


@router.get("/{ticker}/news", response_model=NewsWithAnalysis)
def get_news(
    ticker: str, days: int = 7, user: User = Depends(current_user), clients: ProviderClients = Depends(provider_clients),
):
    finnhub = clients.finnhub
    claude = clients.claude
    try:
        ticker = yfinance_service.normalize_ticker(ticker)
        news = finnhub.get_news(ticker, days)
        summary, sentiment = claude.summarize_news(ticker, news, user.language)
        return NewsWithAnalysis(
            news=news,
            ai_summary=summary,
            sentiment=sentiment,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
