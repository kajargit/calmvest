import asyncio
import os
from contextlib import asynccontextmanager, suppress

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import require_settings

require_settings()

from routers import agent, agent_orders, agent_proposals, agent_suggestions, auth, broker, stocks, news, analysis, watchlist, portfolio, market, metals, settings
from fastapi import Query
from typing import Optional
from services.api_keys import ProviderClients
from models import SearchResult, IPOEvent
from db_models import User
from routers.auth import current_user
from routers.settings import provider_clients
from agent_scheduler import AgentScheduler


@asynccontextmanager
async def lifespan(_app: FastAPI):
    task = asyncio.create_task(AgentScheduler().run_forever())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task


app = FastAPI(title="Calmvest API", version="1.0.0", lifespan=lifespan)

CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5180,http://localhost:3000").split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LOGIN_REQUIRED = [Depends(auth.current_user)]

app.include_router(auth.router)
for protected_router in (stocks, news, analysis, watchlist, portfolio, market, metals, broker, agent, agent_proposals, agent_orders, agent_suggestions, settings):
    app.include_router(protected_router.router, dependencies=LOGIN_REQUIRED)


@app.get("/search", response_model=list[SearchResult], dependencies=LOGIN_REQUIRED)
def search(q: str = Query(min_length=1), clients: ProviderClients = Depends(provider_clients)):
    return clients.finnhub.search_symbols(q)


@app.get("/ipo/calendar", response_model=list[IPOEvent], dependencies=LOGIN_REQUIRED)
def get_ipo_calendar(clients: ProviderClients = Depends(provider_clients)):
    return clients.finnhub.get_ipo_calendar()


@app.get("/ipo/describe", dependencies=LOGIN_REQUIRED)
def describe_ipo(
    name: str = Query(min_length=1), symbol: Optional[str] = None, exchange: Optional[str] = None,
    user: User = Depends(current_user), clients: ProviderClients = Depends(provider_clients),
):
    claude = clients.claude
    try:
        desc = claude.describe_ipo(name, symbol, exchange, user.language)
        return {"description": desc}
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/")
def root():
    return {"status": "ok", "message": "Calmvest API"}
