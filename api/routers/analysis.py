from fastapi import APIRouter, Depends, HTTPException
from db_models import User
from routers.auth import current_user
from routers.settings import provider_clients
from services import yfinance_service
from services.api_keys import ProviderClients
from models import StockAnalysis

router = APIRouter(prefix="/stocks", tags=["analysis"])


@router.get("/{ticker}/analysis", response_model=StockAnalysis)
def get_analysis(ticker: str, user: User = Depends(current_user), clients: ProviderClients = Depends(provider_clients)):
    finnhub = clients.finnhub
    claude = clients.claude
    try:
        ticker = yfinance_service.normalize_ticker(ticker)
        quote = finnhub.get_quote(ticker)
        rsi = finnhub.get_rsi(ticker)
        news = finnhub.get_news(ticker, days=3)
        news_summary, _ = claude.summarize_news(ticker, news, user.language)
        recommendation = finnhub.get_recommendation(ticker)

        result = claude.analyze_stock(
            ticker=ticker,
            quote=quote.model_dump(),
            rsi=rsi,
            news_summary=news_summary,
            recommendation=recommendation,
            language=user.language,
        )

        return StockAnalysis(
            ticker=ticker,
            rsi=rsi,
            **result,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
