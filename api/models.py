from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class StockQuote(BaseModel):
    ticker: str
    current_price: float
    change: float
    change_percent: float
    high: float
    low: float
    open: float
    prev_close: float
    currency: str = "USD"


class NewsItem(BaseModel):
    id: int
    headline: str
    summary: str
    url: str
    source: str
    datetime: int
    image: Optional[str] = None


class NewsWithAnalysis(BaseModel):
    news: list[NewsItem]
    ai_summary: str
    sentiment: str  # positiivne / negatiivne / neutraalne


class StockAnalysis(BaseModel):
    ticker: str
    trend: str
    sentiment: str
    rsi: Optional[float]
    summary: str
    risks: str
    recommendation: str


class CompanyProfile(BaseModel):
    ticker: str
    name: str
    industry: Optional[str] = None
    exchange: Optional[str] = None
    website: Optional[str] = None
    logo: Optional[str] = None
    market_cap: Optional[float] = None
    currency: Optional[str] = None


class KeyMetrics(BaseModel):
    pe: Optional[float] = None
    eps: Optional[float] = None
    pb: Optional[float] = None
    dividend_yield: Optional[float] = None
    revenue_growth: Optional[float] = None
    gross_margin: Optional[float] = None
    net_margin: Optional[float] = None
    roe: Optional[float] = None
    week_52_high: Optional[float] = None
    week_52_low: Optional[float] = None


class InsiderTransaction(BaseModel):
    name: str
    transaction_date: str
    change: int
    shares_after: Optional[int] = None
    transaction_price: Optional[float] = None
    transaction_code: str


class Dividend(BaseModel):
    ticker: str
    ex_date: str
    pay_date: Optional[str] = None
    declaration_date: Optional[str] = None
    amount: float
    currency: Optional[str] = None


class EarningsEvent(BaseModel):
    ticker: str
    date: str
    hour: Optional[str] = None        # bmo = enne avamist, amc = pärast sulgemist
    eps_estimate: Optional[float] = None
    eps_actual: Optional[float] = None
    revenue_estimate: Optional[float] = None
    revenue_actual: Optional[float] = None
    quarter: Optional[int] = None
    year: Optional[int] = None


class SearchResult(BaseModel):
    symbol: str
    description: str
    type: Optional[str] = None


class PortfolioItem(BaseModel):
    ticker: str
    shares: float
    avg_price: float
    currency: str = "USD"


class PortfolioPosition(BaseModel):
    id: str
    ticker: str
    shares: float
    avg_price: float
    current_price: float | None
    current_value: float | None
    cost_basis: float
    pnl: float | None
    pnl_percent: float | None
    currency: str = "USD"


class IPOEvent(BaseModel):
    date: str
    name: str
    symbol: Optional[str] = None
    exchange: Optional[str] = None
    status: Optional[str] = None
    price: Optional[str] = None
    shares: Optional[float] = None
    total_value: Optional[float] = None


class PriceTarget(BaseModel):
    mean: float
    high: Optional[float] = None
    low: Optional[float] = None
    median: Optional[float] = None


class WatchlistItem(BaseModel):
    ticker: str


class MetalItem(BaseModel):
    metal: str  # "gold" | "silver"
    amount: float
    unit: str  # "g" | "oz"
    avg_price: float
    currency: str = "EUR"


class MetalPosition(BaseModel):
    id: str
    metal: str
    amount: float
    unit: str
    avg_price: float
    currency: str
    current_price: float | None
    current_value: float | None
    cost_basis: float
    pnl: float | None
    pnl_percent: float | None


class LoginRequest(BaseModel):
    username: str
    password: str


Language = Literal["et", "en"]


class CurrentUser(BaseModel):
    id: int
    username: str
    language: Language


class LanguageUpdate(BaseModel):
    language: Language


class SetupStatus(BaseModel):
    needs_setup: bool


class SetupRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50, pattern=r"^\S(.*\S)?$")
    password: str = Field(max_length=200)
    language: Language


class BrokerMode(BaseModel):
    mode: str


class BrokerConnectionValues(BaseModel):
    host: str = Field(min_length=1, max_length=255, pattern=r"^\S+$")
    port: int = Field(ge=1, le=65535)
    client_id: int = Field(ge=0)
    account_id: str = Field(min_length=1, max_length=20, pattern=r"^\S+$")


class BrokerConnectionUpdate(BrokerConnectionValues):
    password: str | None = None


class BrokerPosition(BaseModel):
    symbol: str
    sec_type: str
    currency: str
    quantity: float
    avg_cost: float
    market_price: float | None
    market_value: float | None
    unrealized_pnl: float | None


class BrokerAccount(BaseModel):
    account: str
    mode: str
    cash: dict[str, float]
    net_liquidation: dict[str, float]
    positions: list[BrokerPosition]


class AgentLimitValues(BaseModel):
    budget_total_eur: float = Field(ge=0)
    monthly_max_eur: float = Field(ge=0)
    trade_max_eur: float = Field(ge=0)
    max_position_pct: float = Field(ge=0, le=100)
    max_trades_per_day: int = Field(ge=0)
    max_price_deviation_pct: float = Field(ge=0, le=100)


class AgentSettingsUpdate(AgentLimitValues):
    password: str | None = None


class AgentCaps(BaseModel):
    total_eur: float
    monthly_eur: float
    trade_eur: float


class AgentSettingsView(AgentLimitValues):
    kill_switch: bool
    caps: AgentCaps


class KillSwitchRequest(BaseModel):
    active: bool
    password: str | None = None


class ConfirmProposalRequest(BaseModel):
    password: str | None = None


class StrategyTarget(BaseModel):
    symbol: str
    target_pct: float


class AgentStrategyValues(BaseModel):
    amount_per_proposal_eur: float
    targets: list[StrategyTarget]


class ServerMessage(BaseModel):
    code: str
    params: dict


class SkippedTargetView(BaseModel):
    symbol: str
    currency: str
    limit_price: float
    gap_eur: float


class AgentProposalView(BaseModel):
    id: int
    created_at: datetime
    expires_at: datetime
    decided_at: datetime | None
    trigger: str
    status: str
    symbol: str | None
    primary_exchange: str | None
    currency: str | None
    quantity: int | None
    limit_price: float | None
    last_price: float | None
    fx_to_eur: float | None
    amount_eur: float | None
    reason: ServerMessage | None
    violations: list[ServerMessage]
    skipped: list[SkippedTargetView]


class AgentOrderView(BaseModel):
    id: int
    proposal_id: int
    created_at: datetime
    updated_at: datetime
    symbol: str
    primary_exchange: str
    currency: str
    quantity: int
    limit_price: float
    amount_eur: float
    ib_order_id: int | None
    status: str
    filled_quantity: float
    avg_fill_price: float | None
    message: str


class AllocationRequest(BaseModel):
    horizon_years: int = Field(ge=1, le=50)
    risk_level: int = Field(ge=1, le=5)
    bonds_allowed: bool
    preferences: str = Field(default="", max_length=500)
    deep_research: bool = False


class SuggestionTargetView(BaseModel):
    symbol: str
    target_pct: float
    reason: str


class SuggestionCandidateView(BaseModel):
    symbol: str
    reason: str


class SuggestionDroppedView(BaseModel):
    symbol: str
    reason: ServerMessage


class AgentSuggestionView(BaseModel):
    id: int
    created_at: datetime
    status: str
    model: str
    answers: dict
    candidates: list[SuggestionCandidateView]
    dropped: list[SuggestionDroppedView]
    research: list[dict]
    web_notes: str | None
    targets: list[SuggestionTargetView]
    summary: str
    risks: list[str]


class AgentAuditView(BaseModel):
    id: int
    created_at: datetime
    event: str
    details: dict


ApiKeyProvider = Literal["finnhub", "anthropic"]


class ApiKeyStatus(BaseModel):
    provider: ApiKeyProvider
    configured: bool
    last4: str | None
    updated_at: datetime | None


class ApiKeyUpdate(BaseModel):
    api_key: str = Field(min_length=1, max_length=500, pattern=r"^\S+$")
    password: str | None = None


class AgentAutomationSettings(BaseModel):
    auto_proposals: bool


class SettingsAuditView(BaseModel):
    id: int
    created_at: datetime
    event: str
    details: dict
