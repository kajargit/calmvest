from fastapi import APIRouter, Depends, HTTPException
from db_models import User
from routers.auth import current_user
from services import finnhub_service, claude_service, yfinance_service
from models import StockAnalysis

router = APIRouter(prefix="/stocks", tags=["analysis"])


@router.get("/{ticker}/analysis", response_model=StockAnalysis)
def get_analysis(ticker: str, user: User = Depends(current_user)):
    try:
        ticker = yfinance_service.normalize_ticker(ticker)
        quote = finnhub_service.get_quote(ticker)
        rsi = finnhub_service.get_rsi(ticker)
        news = finnhub_service.get_news(ticker, days=3)
        news_summary, _ = claude_service.summarize_news(ticker, news, user.language)
        recommendation = finnhub_service.get_recommendation(ticker)

        result = claude_service.analyze_stock(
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
