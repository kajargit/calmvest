from fastapi import APIRouter, Depends, HTTPException
from db_models import User
from routers.auth import current_user
from routers.settings import provider_clients
from services import yfinance_service
from services.api_keys import ProviderClients

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/fear-greed")
def get_fear_greed():
    try:
        return yfinance_service.get_fear_greed()
    except yfinance_service.MarketDataUnavailable as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/indices")
def get_indices():
    return yfinance_service.get_market_indices()


@router.get("/sectors")
def get_sectors():
    return yfinance_service.get_sectors()


@router.get("/overview")
def get_overview(user: User = Depends(current_user), clients: ProviderClients = Depends(provider_clients)):
    finnhub = clients.finnhub
    claude = clients.claude
    try:
        indices = yfinance_service.get_market_indices()
        sectors = yfinance_service.get_sectors()
        news = finnhub.get_general_news()
        text = claude.market_overview(indices, sectors, news, user.language)
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
