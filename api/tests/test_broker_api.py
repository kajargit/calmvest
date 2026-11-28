from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models import BrokerConnection, User
from routers import broker
from services import ibkr

ACCOUNT = "DU123"


class FakeIB:
    def __init__(self):
        self.disconnected = False

    def accountValues(self, account=""):
        return [
            SimpleNamespace(account=account, tag="$LEDGER-CashBalance", value="1000", currency="EUR", modelCode=""),
            SimpleNamespace(account=account, tag="NetLiquidation", value="1500", currency="EUR", modelCode=""),
        ]

    def portfolio(self, account=""):
        contract = SimpleNamespace(symbol="AAPL", secType="STK", currency="USD")
        return [SimpleNamespace(
            account=account, contract=contract, position=2.0, averageCost=190.25,
            marketPrice=200.0, marketValue=400.0, unrealizedPNL=19.5, realizedPNL=0.0,
        )]

    def disconnect(self):
        self.disconnected = True


@pytest.fixture(autouse=True)
def paper_mode(monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "paper")


@pytest.fixture
def connect_alice(users_engine):
    with Session(users_engine) as session:
        user_id = session.scalar(select(User.id).where(User.username == "alice"))
        session.add(BrokerConnection(user_id=user_id, host="127.0.0.1", port=4002, client_id=1, account_id=ACCOUNT))
        session.commit()


@pytest.fixture
def fake_gateway(monkeypatch):
    fake = FakeIB()
    used = []

    async def connect_async(connection):
        used.append(connection.account_id)
        return fake

    monkeypatch.setattr(ibkr, "connect_async", connect_async)
    return SimpleNamespace(ib=fake, used=used)


def _raise_on_connect(monkeypatch, error):
    async def connect_async(connection):
        raise error

    monkeypatch.setattr(ibkr, "connect_async", connect_async)


def test_account_returns_snapshot(make_client, connect_alice, fake_gateway):
    response = make_client(broker.router, username="alice").get("/broker/account")
    assert response.status_code == 200
    assert response.json() == {
        "account": ACCOUNT,
        "mode": "paper",
        "cash": {"EUR": 1000.0},
        "net_liquidation": {"EUR": 1500.0},
        "positions": [{"symbol": "AAPL", "sec_type": "STK", "currency": "USD", "quantity": 2.0, "avg_cost": 190.25,
                       "market_price": 200.0, "market_value": 400.0, "unrealized_pnl": 19.5}],
    }
    assert fake_gateway.used == [ACCOUNT]
    assert fake_gateway.ib.disconnected


def test_account_without_connection_is_404(make_client, connect_alice, fake_gateway):
    response = make_client(broker.router, username="bob").get("/broker/account")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "broker_not_connected"
    assert fake_gateway.used == []


def test_account_requires_login(make_client, connect_alice, fake_gateway):
    assert make_client(broker.router).get("/broker/account").status_code == 401
    assert fake_gateway.used == []


def test_account_gateway_unreachable_is_503(make_client, connect_alice, monkeypatch):
    _raise_on_connect(monkeypatch, ConnectionRefusedError("refused"))
    response = make_client(broker.router, username="alice").get("/broker/account")
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "gateway_unreachable"


def test_account_wrong_gateway_account_is_409(make_client, connect_alice, monkeypatch):
    _raise_on_connect(monkeypatch, ibkr.AccountMismatchError("mismatch"))
    response = make_client(broker.router, username="alice").get("/broker/account")
    assert response.status_code == 409
