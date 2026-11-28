from types import SimpleNamespace

import pytest
import yfinance

from routers import metals
from services import yfinance_service

GOLD = {"metal": "gold", "amount": 2.0, "unit": "oz", "avg_price": 1500.0, "currency": "USD"}


@pytest.fixture(autouse=True)
def fake_market(monkeypatch):
    class FakeTicker:
        def __init__(self, _symbol: str) -> None:
            self.fast_info = SimpleNamespace(last_price=2000.0)

    monkeypatch.setattr(yfinance, "Ticker", FakeTicker)
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 1.0)


@pytest.fixture
def alice(make_client):
    return make_client(metals.router, username="alice")


@pytest.fixture
def bob(make_client):
    return make_client(metals.router, username="bob")


def _add(client, item: dict = GOLD) -> None:
    assert client.post("/metals", json=item).status_code == 200


def _metals(client) -> list[dict]:
    response = client.get("/metals")
    assert response.status_code == 200
    return response.json()


def test_added_metal_is_listed(alice):
    _add(alice)
    [position] = _metals(alice)
    assert (position["metal"], position["amount"], position["unit"]) == ("gold", 2.0, "oz")
    assert position["cost_basis"] == 3000.0
    assert position["current_value"] == 4000.0


def test_update_own_metal(alice):
    _add(alice)
    metal_id = _metals(alice)[0]["id"]
    response = alice.put(f"/metals/{metal_id}", json={**GOLD, "metal": "silver", "amount": 10.0})
    assert response.status_code == 200
    [position] = _metals(alice)
    assert (position["metal"], position["amount"]) == ("silver", 10.0)


def test_delete_own_metal(alice):
    _add(alice)
    metal_id = _metals(alice)[0]["id"]
    assert alice.delete(f"/metals/{metal_id}").status_code == 200
    assert _metals(alice) == []


def test_users_do_not_see_each_others_metals(alice, bob):
    _add(alice)
    assert _metals(bob) == []


def test_cannot_update_other_users_metal(alice, bob):
    _add(alice)
    metal_id = _metals(alice)[0]["id"]
    response = bob.put(f"/metals/{metal_id}", json={**GOLD, "amount": 99.0})
    assert response.status_code == 404
    assert _metals(alice)[0]["amount"] == 2.0


def test_cannot_delete_other_users_metal(alice, bob):
    _add(alice)
    metal_id = _metals(alice)[0]["id"]
    bob.delete(f"/metals/{metal_id}")
    assert len(_metals(alice)) == 1


@pytest.mark.parametrize("method, path, body", [
    ("GET", "/metals", None),
    ("GET", "/metals/prices", None),
    ("POST", "/metals", GOLD),
    ("PUT", "/metals/some-id", GOLD),
    ("DELETE", "/metals/some-id", None),
])
def test_endpoints_require_login(make_client, method, path, body):
    client = make_client(metals.router)
    assert client.request(method, path, json=body).status_code == 401


class NoPriceTicker:
    def __init__(self, _symbol: str) -> None:
        self.fast_info = SimpleNamespace(last_price=None)


def test_missing_spot_price_gives_missing_value_not_zero(alice, monkeypatch):
    monkeypatch.setattr(yfinance, "Ticker", NoPriceTicker)
    _add(alice)
    [position] = _metals(alice)
    assert position["current_price"] is None
    assert position["current_value"] is None
    assert position["pnl"] is None
    assert position["cost_basis"] == 3000.0


def test_eur_metal_without_forex_rate_gives_missing_value_not_usd(alice, monkeypatch):
    def failing_rate(_a: str, _b: str) -> float:
        raise RuntimeError("no rate")

    monkeypatch.setattr(yfinance_service, "get_forex_rate", failing_rate)
    _add(alice, {**GOLD, "currency": "EUR"})
    [position] = _metals(alice)
    assert position["current_price"] is None


def test_eur_metal_is_converted(alice, monkeypatch):
    monkeypatch.setattr(yfinance_service, "get_forex_rate", lambda _a, _b: 2.0)
    _add(alice, {**GOLD, "currency": "EUR"})
    [position] = _metals(alice)
    assert position["current_price"] == 1000.0


def test_prices_endpoint_returns_none_for_missing_spot(alice, monkeypatch):
    monkeypatch.setattr(yfinance, "Ticker", NoPriceTicker)
    prices = alice.get("/metals/prices").json()
    assert prices["gold_usd_oz"] is None
    assert prices["silver_eur_g"] is None


def test_prices_endpoint_keys(alice):
    prices = alice.get("/metals/prices").json()
    assert set(prices) == {
        f"{metal}_{currency}_{unit}"
        for metal in ("gold", "silver") for currency in ("usd", "eur") for unit in ("oz", "g")
    }
    assert prices["gold_usd_oz"] == 2000.0
