import pytest

from models import StockQuote
from routers import watchlist
from services import finnhub_service, yfinance_service


@pytest.fixture(autouse=True)
def fake_quotes(monkeypatch, finnhub_keys):
    def quote(ticker: str) -> StockQuote:
        return StockQuote(
            ticker=ticker, current_price=1.0, change=0.0, change_percent=0.0,
            high=1.0, low=1.0, open=1.0, prev_close=1.0,
        )

    monkeypatch.setattr(finnhub_service.FinnhubService, "get_quote", staticmethod(quote))
    monkeypatch.setattr(yfinance_service, "get_quote", quote)


@pytest.fixture
def alice(make_client):
    return make_client(watchlist.router, username="alice")


@pytest.fixture
def bob(make_client):
    return make_client(watchlist.router, username="bob")


def _add(client, ticker: str) -> list[str]:
    response = client.post("/watchlist", json={"ticker": ticker})
    assert response.status_code == 200
    return response.json()["watchlist"]


def _listed_tickers(client) -> list[str]:
    return [quote["ticker"] for quote in client.get("/watchlist").json()]


def test_new_user_has_empty_watchlist(alice):
    assert alice.get("/watchlist").json() == []


def test_added_tickers_are_listed_in_insertion_order(alice):
    for ticker in ("nvda", "AAPL", "TSM1T.TL"):
        _add(alice, ticker)
    expected = ["NVDA", "AAPL", "TSM1T.TL", "MSFT"]
    assert _add(alice, "MSFT") == expected
    assert _listed_tickers(alice) == expected


def test_adding_existing_ticker_does_not_duplicate(alice):
    _add(alice, "AAPL")
    assert _add(alice, "aapl") == ["AAPL"]


def test_remove_is_case_insensitive(alice):
    _add(alice, "AAPL")
    _add(alice, "NVDA")
    response = alice.delete("/watchlist/aapl")
    assert response.status_code == 200
    assert response.json()["watchlist"] == ["NVDA"]


def test_users_do_not_see_each_others_watchlist(alice, bob):
    _add(alice, "AAPL")
    assert bob.get("/watchlist").json() == []
    assert _add(bob, "NVDA") == ["NVDA"]
    assert _listed_tickers(alice) == ["AAPL"]


def test_removing_does_not_affect_other_user(alice, bob):
    _add(alice, "AAPL")
    _add(bob, "AAPL")
    bob.delete("/watchlist/AAPL")
    assert _listed_tickers(bob) == []
    assert _listed_tickers(alice) == ["AAPL"]


@pytest.mark.parametrize("method, path", [
    ("GET", "/watchlist"),
    ("POST", "/watchlist"),
    ("GET", "/watchlist/dividends"),
    ("GET", "/watchlist/earnings"),
    ("GET", "/watchlist/news"),
    ("DELETE", "/watchlist/AAPL"),
])
def test_endpoints_require_login(make_client, method, path):
    client = make_client(watchlist.router)
    body = {"ticker": "AAPL"} if method == "POST" else None
    assert client.request(method, path, json=body).status_code == 401
