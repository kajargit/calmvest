from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from conftest import TEST_PASSWORD
from db_models import BrokerConnection, User
from routers import agent, broker, settings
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


CONNECTION = {"host": "host.docker.internal", "port": 4002, "client_id": 1, "account_id": "DU999"}


def _clients(make_client, username="alice"):
    return make_client(broker.router, settings.router, username=username)


def _put(client, values=CONNECTION, password=TEST_PASSWORD):
    return client.put("/broker/connection", json={**values, "password": password})


def _broker_audit(client) -> list[dict]:
    return [entry for entry in client.get("/settings/audit").json() if entry["event"] == "broker_connection_changed"]


def test_get_connection_returns_saved_values(make_client, connect_alice):
    response = _clients(make_client).get("/broker/connection")
    assert response.status_code == 200
    assert response.json() == {"host": "127.0.0.1", "port": 4002, "client_id": 1, "account_id": ACCOUNT}


def test_get_connection_without_connection_is_404(make_client, connect_alice):
    response = _clients(make_client, "bob").get("/broker/connection")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "broker_not_connected"


def test_put_creates_connection_and_audit(make_client):
    client = _clients(make_client)
    response = _put(client)
    assert response.status_code == 200
    assert response.json() == CONNECTION
    assert client.get("/broker/connection").json() == CONNECTION
    [entry] = _broker_audit(client)
    assert entry["details"] == {"old": None, "new": CONNECTION}


def test_put_updates_existing_connection(make_client, connect_alice):
    client = _clients(make_client)
    assert _put(client).status_code == 200
    assert client.get("/broker/connection").json() == CONNECTION
    [entry] = _broker_audit(client)
    assert entry["details"]["old"] == {"host": "127.0.0.1", "port": 4002, "client_id": 1, "account_id": ACCOUNT}


def test_put_unchanged_values_write_no_audit(make_client):
    client = _clients(make_client)
    assert _put(client).status_code == 200
    assert _put(client).status_code == 200
    assert len(_broker_audit(client)) == 1


@pytest.mark.parametrize("password, code", [
    (None, "password_required_broker"), ("", "password_required_broker"), ("vale-parool", "wrong_password"),
])
def test_put_without_valid_password_is_rejected(make_client, password, code):
    client = _clients(make_client)
    response = _put(client, password=password)
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == code
    assert client.get("/broker/connection").status_code == 404
    assert _broker_audit(client) == []


LIVE_CONNECTION = {**CONNECTION, "port": 4001, "account_id": "U1234567"}


def test_put_non_paper_account_is_rejected(make_client):
    client = _clients(make_client)
    response = _put(client, LIVE_CONNECTION)
    assert response.status_code == 422
    assert response.json()["detail"] == {"code": "account_mode_mismatch", "params": {"mode": "paper"}}
    assert client.get("/broker/connection").status_code == 404


def test_live_mode_accepts_live_account(make_client, monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    client = _clients(make_client)
    assert _put(client, LIVE_CONNECTION).status_code == 200
    assert client.get("/broker/connection").json() == LIVE_CONNECTION


def test_live_mode_rejects_paper_account(make_client, monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    client = _clients(make_client)
    response = _put(client)
    assert response.status_code == 422
    assert response.json()["detail"] == {"code": "account_mode_mismatch", "params": {"mode": "live"}}
    assert client.get("/broker/connection").status_code == 404


def test_account_of_other_mode_is_409(make_client, connect_alice, monkeypatch):
    _raise_on_connect(monkeypatch, ibkr.AccountModeMismatchError("mismatch"))
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    response = make_client(broker.router, username="alice").get("/broker/account")
    assert response.status_code == 409
    assert response.json()["detail"] == {"code": "account_mode_mismatch", "params": {"mode": "live"}}


@pytest.mark.parametrize("field, value", [
    ("port", 0), ("port", 65536), ("client_id", -1), ("host", ""), ("host", "local host"), ("account_id", ""),
])
def test_put_invalid_values_are_rejected(make_client, field, value):
    client = _clients(make_client)
    assert _put(client, {**CONNECTION, field: value}).status_code == 422
    assert client.get("/broker/connection").status_code == 404


def test_put_requires_login(make_client):
    assert _put(make_client(broker.router)).status_code == 401


def test_connection_is_per_user(make_client):
    assert _put(_clients(make_client)).status_code == 200
    assert _clients(make_client, "bob").get("/broker/connection").status_code == 404


def test_mode_is_reported_without_connection(make_client):
    response = make_client(broker.router, username="alice").get("/broker/mode")
    assert response.status_code == 200
    assert response.json() == {"mode": "paper"}


def test_mode_reports_live(make_client, monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    response = make_client(broker.router, username="alice").get("/broker/mode")
    assert response.json() == {"mode": "live"}


def test_mode_requires_login(make_client):
    assert make_client(broker.router).get("/broker/mode").status_code == 401


def test_broker_change_is_not_in_agent_audit(make_client):
    client = make_client(broker.router, settings.router, agent.router, username="alice")
    assert _put(client).status_code == 200
    assert [e for e in client.get("/agent/audit").json() if e["event"] == "broker_connection_changed"] == []
