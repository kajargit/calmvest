from types import SimpleNamespace

import pytest
import yfinance
from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models import MetalEntry, User
from models import StockQuote
from routers import portfolio
from services import claude_service, finnhub_service, yfinance_service


@pytest.fixture(autouse=True)
def fake_market(monkeypatch, finnhub_keys):
    def quote(ticker: str) -> StockQuote:
        return StockQuote(
            ticker=ticker, current_price=10.0, change=0.0, change_percent=0.0,
            high=10.0, low=10.0, open=10.0, prev_close=10.0,
        )

    class FakeTicker:
        def __init__(self, _symbol: str) -> None:
            self.info = {"sector": "Technology"}
            self.fast_info = SimpleNamespace(last_price=2000.0)

    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(quote))
    monkeypatch.setattr(yfinance_service, "get_quote", quote)
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 1.0)
    monkeypatch.setattr(yfinance, "Ticker", FakeTicker)


@pytest.fixture
def claude_input(monkeypatch, anthropic_keys):
    received: list[list[dict]] = []

    def analyze(enriched: list[dict], language: str) -> dict:
        assert language == "et"
        received.append(enriched)
        return {"summary": "ok"}

    monkeypatch.setattr(claude_service.ClaudeService, "analyze_portfolio", staticmethod(analyze))
    return received


@pytest.fixture
def alice(make_client):
    return make_client(portfolio.router, username="alice")


@pytest.fixture
def bob(make_client):
    return make_client(portfolio.router, username="bob")


def _add(client, ticker: str, shares: float = 1.0, avg_price: float = 5.0, currency: str = "USD") -> None:
    response = client.post("/portfolio", json={
        "ticker": ticker, "shares": shares, "avg_price": avg_price, "currency": currency,
    })
    assert response.status_code == 200


def _positions(client) -> list[dict]:
    response = client.get("/portfolio")
    assert response.status_code == 200
    return response.json()


def _add_metal(users_engine, username: str) -> None:
    with Session(users_engine) as session:
        user_id = session.scalar(select(User.id).where(User.username == username))
        session.add(MetalEntry(
            user_id=user_id, metal="gold", amount=1.0, unit="oz", avg_price=1500.0, currency="USD",
        ))
        session.commit()


def test_added_position_is_listed(alice):
    _add(alice, "aapl", shares=2.0, avg_price=5.0)
    [position] = _positions(alice)
    assert position["ticker"] == "AAPL"
    assert position["cost_basis"] == 10.0
    assert position["current_value"] == 20.0


def test_update_own_position(alice):
    _add(alice, "AAPL")
    position_id = _positions(alice)[0]["id"]
    response = alice.put(f"/portfolio/{position_id}", json={
        "ticker": "NVDA", "shares": 3.0, "avg_price": 4.0, "currency": "USD",
    })
    assert response.status_code == 200
    [position] = _positions(alice)
    assert (position["ticker"], position["shares"], position["avg_price"]) == ("NVDA", 3.0, 4.0)


def test_cannot_update_other_users_position(alice, bob):
    _add(alice, "AAPL", shares=1.0)
    position_id = _positions(alice)[0]["id"]
    response = bob.put(f"/portfolio/{position_id}", json={
        "ticker": "NVDA", "shares": 99.0, "avg_price": 1.0, "currency": "USD",
    })
    assert response.status_code == 404
    [position] = _positions(alice)
    assert (position["ticker"], position["shares"]) == ("AAPL", 1.0)


def test_cannot_delete_other_users_position(alice, bob):
    _add(alice, "AAPL")
    position_id = _positions(alice)[0]["id"]
    bob.delete(f"/portfolio/{position_id}")
    assert len(_positions(alice)) == 1


def test_users_do_not_see_each_others_positions(alice, bob):
    _add(alice, "AAPL")
    assert _positions(bob) == []


def test_delete_own_position(alice):
    _add(alice, "AAPL")
    position_id = _positions(alice)[0]["id"]
    assert alice.delete(f"/portfolio/{position_id}").status_code == 200
    assert _positions(alice) == []


def test_analyze_sends_only_own_stocks_and_metals(alice, bob, users_engine, claude_input):
    _add(alice, "AAPL")
    _add(bob, "NVDA")
    _add_metal(users_engine, "alice")
    _add_metal(users_engine, "bob")

    response = alice.get("/portfolio/analyze")

    assert response.status_code == 200
    [enriched] = claude_input
    assert [item["ticker"] for item in enriched if item["type"] == "stock"] == ["AAPL"]
    assert len([item for item in enriched if item["type"] == "metal"]) == 1


def test_analyze_empty_portfolio_ignores_other_users_data(alice, bob, users_engine, claude_input):
    _add(bob, "NVDA")
    _add_metal(users_engine, "bob")
    response = alice.get("/portfolio/analyze")
    assert response.status_code == 400
    assert claude_input == []


VALID_ITEM = {"ticker": "AAPL", "shares": 1.0, "avg_price": 1.0, "currency": "USD"}


@pytest.mark.parametrize("method, path, body", [
    ("GET", "/portfolio", None),
    ("GET", "/portfolio/analyze", None),
    ("GET", "/portfolio/forex", None),
    ("POST", "/portfolio", VALID_ITEM),
    ("PUT", "/portfolio/some-id", VALID_ITEM),
    ("DELETE", "/portfolio/some-id", None),
])
def test_endpoints_require_login(make_client, method, path, body):
    client = make_client(portfolio.router)
    assert client.request(method, path, json=body).status_code == 401


def _failing_quote(ticker: str):
    raise RuntimeError(f"no quote for {ticker}")


def test_failed_quote_gives_missing_price_not_zero(alice, monkeypatch):
    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(_failing_quote))
    _add(alice, "AAPL", shares=2.0, avg_price=5.0)
    [position] = _positions(alice)
    assert position["current_price"] is None
    assert position["current_value"] is None
    assert position["pnl"] is None
    assert position["pnl_percent"] is None
    assert position["cost_basis"] == 10.0


def test_zero_quote_gives_missing_price(alice, monkeypatch):
    def zero_quote(ticker: str) -> StockQuote:
        return StockQuote(
            ticker=ticker, current_price=0.0, change=0.0, change_percent=0.0,
            high=0.0, low=0.0, open=0.0, prev_close=0.0,
        )

    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(zero_quote))
    _add(alice, "UNKNOWN")
    [position] = _positions(alice)
    assert position["current_price"] is None


def test_missing_forex_rate_gives_missing_price_not_unconverted(alice, monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 0.0)
    _add(alice, "AAPL", currency="EUR")
    [position] = _positions(alice)
    assert position["current_price"] is None


def test_forex_rate_converts_price(alice, monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 0.5)
    _add(alice, "AAPL", currency="EUR")
    [position] = _positions(alice)
    assert position["current_price"] == 5.0


def test_one_missing_price_does_not_hide_other_positions(alice, monkeypatch):
    def quote(ticker: str) -> StockQuote:
        if ticker == "BAD":
            raise RuntimeError("no quote")
        return StockQuote(
            ticker=ticker, current_price=10.0, change=0.0, change_percent=0.0,
            high=10.0, low=10.0, open=10.0, prev_close=10.0,
        )

    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(quote))
    _add(alice, "AAPL")
    _add(alice, "BAD")
    prices = {p["ticker"]: p["current_price"] for p in _positions(alice)}
    assert prices == {"AAPL": 10.0, "BAD": None}


def test_analyze_stops_when_stock_price_missing(alice, monkeypatch, claude_input):
    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(_failing_quote))
    _add(alice, "AAPL")
    response = alice.get("/portfolio/analyze")
    assert response.status_code == 503
    assert response.json()["detail"]["params"]["symbols"] == ["AAPL"]
    assert claude_input == []


def test_analyze_stops_when_metal_price_missing(alice, users_engine, monkeypatch, claude_input):
    class NoPriceTicker:
        def __init__(self, _symbol: str) -> None:
            self.info = {}
            self.fast_info = SimpleNamespace(last_price=None)

    monkeypatch.setattr(yfinance, "Ticker", NoPriceTicker)
    _add_metal(users_engine, "alice")
    response = alice.get("/portfolio/analyze")
    assert response.status_code == 503
    assert response.json()["detail"]["params"]["metals"] == ["gold"]
    assert claude_input == []


def test_forex_endpoint_returns_none_for_missing_rate(alice, monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 0.0)
    assert alice.get("/portfolio/forex").json() == {"EURUSD": None, "GBPUSD": None, "GBPEUR": None}


def test_analyze_converts_all_values_to_eur(alice, users_engine, monkeypatch, claude_input):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda a, b: 0.5 if (a, b) == ("USD", "EUR") else 1.0)
    _add(alice, "AAPL", shares=2.0, avg_price=5.0, currency="USD")
    _add_metal(users_engine, "alice")

    assert alice.get("/portfolio/analyze").status_code == 200

    [enriched] = claude_input
    stock = next(item for item in enriched if item["type"] == "stock")
    metal = next(item for item in enriched if item["type"] == "metal")
    assert (stock["current_value"], stock["cost_basis"], stock["currency"]) == (10.0, 5.0, "EUR")
    assert (metal["current_value"], metal["cost_basis"], metal["currency"]) == (1000.0, 750.0, "EUR")
    assert stock["pnl_percent"] == 100.0


def test_analyze_stops_when_eur_rate_missing(alice, monkeypatch, claude_input):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda a, b: 0.0 if (a, b) == ("USD", "EUR") else 1.0)
    _add(alice, "AAPL", currency="USD")
    response = alice.get("/portfolio/analyze")
    assert response.status_code == 503
    assert response.json()["detail"] == {"code": "analysis_fx_missing", "params": {"pairs": ["USD→EUR"]}}
    assert claude_input == []
