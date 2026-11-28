from types import SimpleNamespace

import pandas as pd
import pytest
import yfinance

from routers import market
from services import yfinance_service


SECTORS = [{"change_percent": 1.0}, {"change_percent": -1.0}]


def _fake_yfinance(monkeypatch, vix_price, history_days=60, sectors=SECTORS):
    class FakeTicker:
        def __init__(self, symbol: str) -> None:
            self.fast_info = SimpleNamespace(last_price=vix_price if symbol == "^VIX" else None)

        def history(self, period: str):
            return pd.DataFrame({"Close": [100.0] * history_days})

    monkeypatch.setattr(yfinance, "Ticker", FakeTicker)
    monkeypatch.setattr(yfinance_service, "get_sectors", lambda: sectors)


@pytest.fixture
def client(make_client):
    return make_client(market.router, username="alice")


def test_fear_greed_uses_vix(client, monkeypatch):
    _fake_yfinance(monkeypatch, 20.0)
    response = client.get("/market/fear-greed")
    assert response.status_code == 200
    body = response.json()
    assert body["vix"] == 20.0
    assert body["vix_score"] == 67
    assert body["score"] == 57
    assert body["label"] == "Ahnus"


@pytest.mark.parametrize("vix_price", [None, 0.0])
def test_fear_greed_fails_without_vix(client, monkeypatch, vix_price):
    _fake_yfinance(monkeypatch, vix_price)
    response = client.get("/market/fear-greed")
    assert response.status_code == 503
    assert response.json()["detail"] == "VIX hind puudub"


def test_fear_greed_fails_without_sp500_history(client, monkeypatch):
    _fake_yfinance(monkeypatch, 20.0, history_days=10)
    response = client.get("/market/fear-greed")
    assert response.status_code == 503
    assert response.json()["detail"] == "S&P 500 ajalugu puudub"


def test_fear_greed_fails_without_sectors(client, monkeypatch):
    _fake_yfinance(monkeypatch, 20.0, sectors=[])
    response = client.get("/market/fear-greed")
    assert response.status_code == 503
    assert response.json()["detail"] == "Sektorite andmed puuduvad"


def test_indices_returns_service_data(client, monkeypatch):
    data = [{"name": "S&P 500", "ticker": "SPY", "change_percent": 0.41}]
    monkeypatch.setattr(yfinance_service, "get_market_indices", lambda: data)
    response = client.get("/market/indices")
    assert response.status_code == 200
    assert response.json() == data


def test_indices_empty_when_no_data(client, monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_market_indices", lambda: [])
    response = client.get("/market/indices")
    assert response.status_code == 200
    assert response.json() == []
