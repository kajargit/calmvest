import pytest
import yfinance

from models import StockQuote
from routers import portfolio, stocks, watchlist
from services import finnhub_service, pricing, yfinance_service
from services.api_keys import ApiKeyMissing, ProviderClients

BALTIC = "TSM1T.TL"


def _quote(ticker: str) -> StockQuote:
    return StockQuote(
        ticker=ticker, current_price=2.0, change=0.0, change_percent=0.0,
        high=2.0, low=2.0, open=2.0, prev_close=2.0,
    )


@pytest.fixture(autouse=True)
def fake_quotes(monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_quote", _quote)
    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(_quote))


def test_missing_finnhub_key_raises_409():
    with pytest.raises(ApiKeyMissing) as error:
        ProviderClients({}).finnhub
    assert error.value.status_code == 409
    assert error.value.detail == {"code": "api_key_missing", "params": {"provider": "finnhub"}}


def test_finnhub_service_is_cached_per_key():
    first = ProviderClients({"finnhub": "key-one"}).finnhub
    assert ProviderClients({"finnhub": "key-one"}).finnhub is first
    assert ProviderClients({"finnhub": "key-two"}).finnhub is not first


def test_missing_anthropic_key_raises_409():
    with pytest.raises(ApiKeyMissing) as error:
        ProviderClients({"finnhub": "key-one"}).claude
    assert error.value.detail == {"code": "api_key_missing", "params": {"provider": "anthropic"}}


def test_anthropic_client_uses_user_key_and_is_cached():
    clients = ProviderClients({"anthropic": "sk-ant-user"})
    assert clients.anthropic_client.api_key == "sk-ant-user"
    assert ProviderClients({"anthropic": "sk-ant-user"}).anthropic_client is clients.anthropic_client
    assert ProviderClients({"anthropic": "sk-ant-other"}).anthropic_client is not clients.anthropic_client


def test_portfolio_analysis_without_anthropic_key_is_409(make_client, finnhub_keys, monkeypatch):
    class FakeTicker:
        def __init__(self, _symbol):
            self.info = {"sector": "Technology"}

    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 1.0)
    monkeypatch.setattr(yfinance, "Ticker", FakeTicker)
    client = make_client(portfolio.router, username="alice")
    position = {"ticker": "AAPL", "shares": 1, "avg_price": 1.0, "currency": "USD"}
    assert client.post("/portfolio", json=position).status_code == 200
    response = client.get("/portfolio/analyze")
    assert response.status_code == 409
    assert response.json()["detail"] == {"code": "api_key_missing", "params": {"provider": "anthropic"}}


def test_us_price_without_key_fails_loudly():
    with pytest.raises(ApiKeyMissing):
        pricing.stock_price("AAPL", "USD", {}, ProviderClients({}))


def test_baltic_price_needs_no_finnhub_key(monkeypatch):
    monkeypatch.setattr(yfinance_service, "native_currency", lambda ticker: "EUR")
    assert pricing.stock_price(BALTIC, "EUR", {}, ProviderClients({})) == 2.0


def test_us_quote_without_key_is_409(make_client):
    response = make_client(stocks.router, username="alice").get("/stocks/AAPL/quote")
    assert response.status_code == 409
    assert response.json()["detail"] == {"code": "api_key_missing", "params": {"provider": "finnhub"}}


def test_baltic_quote_without_key_works(make_client):
    response = make_client(stocks.router, username="alice").get(f"/stocks/{BALTIC}/quote")
    assert response.status_code == 200
    assert response.json()["current_price"] == 2.0


def test_us_quote_with_key_works(make_client, finnhub_keys):
    response = make_client(stocks.router, username="alice").get("/stocks/AAPL/quote")
    assert response.status_code == 200


def test_watchlist_with_us_ticker_without_key_is_409_not_empty(make_client):
    client = make_client(watchlist.router, username="alice")
    assert client.post("/watchlist", json={"ticker": "AAPL"}).status_code == 200
    response = client.get("/watchlist")
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "api_key_missing"


def test_baltic_watchlist_without_key_works(make_client):
    client = make_client(watchlist.router, username="alice")
    assert client.post("/watchlist", json={"ticker": BALTIC}).status_code == 200
    response = client.get("/watchlist")
    assert response.status_code == 200
    assert [q["ticker"] for q in response.json()] == [BALTIC]
