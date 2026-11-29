from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from conftest import TEST_PASSWORD
from db_models import AgentProposal, BrokerConnection, User
from routers import agent, agent_orders, agent_proposals
from services import ibkr, markets, pricing

CAPS_ENV = {"AGENT_MAX_TOTAL_EUR": "10000", "AGENT_MAX_MONTHLY_EUR": "1000", "AGENT_MAX_TRADE_EUR": "500"}
LIMITS = {
    "budget_total_eur": 5000.0, "monthly_max_eur": 500.0, "trade_max_eur": 250.0,
    "max_position_pct": 40.0, "max_trades_per_day": 3, "max_price_deviation_pct": 1.0,
}
STRATEGY = {
    "amount_per_proposal_eur": 150.0,
    "targets": [{"symbol": "AAPL", "target_pct": 60.0}, {"symbol": "MSFT", "target_pct": 40.0}],
}
ACCOUNT = "DU123"
XETRA_STRATEGY = {"amount_per_proposal_eur": 150.0, "targets": [{"symbol": "VWCE.DE", "target_pct": 100.0}]}


def _liquid_hours(market_open) -> str:
    today = datetime.now(UTC).date()
    if market_open is True:
        return f"{today - timedelta(days=1):%Y%m%d}:0000-{today + timedelta(days=2):%Y%m%d}:0000"
    if market_open is False:
        return f"{today:%Y%m%d}:CLOSED"
    return ""


class FakeIB:
    def __init__(self, positions):
        self.positions = positions
        self.disconnected = False

    def accountValues(self, account=""):
        return []

    def portfolio(self, account=""):
        return [
            SimpleNamespace(
                contract=SimpleNamespace(
                    symbol=markets.ib_symbol(symbol), secType="STK", currency=markets.market_for(symbol).currency,
                ),
                position=quantity,
                averageCost=1.0, marketPrice=float("nan"), marketValue=float("nan"), unrealizedPNL=float("nan"),
            )
            for symbol, quantity in self.positions.items()
        ]

    def disconnect(self):
        self.disconnected = True


@pytest.fixture(autouse=True)
def environment(monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "paper")
    for name, value in CAPS_ENV.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def market(monkeypatch):
    state = SimpleNamespace(
        prices={"AAPL": 100.0, "MSFT": 50.0, "VWCE.DE": 100.0}, fx=0.9, positions={}, connects=0, ib=None,
        exchanges={"AAPL": "NASDAQ", "MSFT": "NASDAQ", "VWCE.DE": "IBIS"}, stock_types={"VWCE.DE": "ETF"},
        market_open=True, trading_connects=0, placed=[], place_error=None,
        order_state=ibkr.IbOrderState(status="Submitted", filled=0.0, avg_fill_price=None, message=""),
        refresh_states={},
    )

    async def connect_async(connection):
        state.connects += 1
        state.ib = FakeIB(state.positions)
        return state.ib

    async def connect_trading_async(connection):
        state.trading_connects += 1
        state.ib = FakeIB(state.positions)
        return state.ib

    async def place_limit_buy(ib, connection, symbol, exchange, quantity, limit_price, order_ref):
        if state.place_error:
            raise state.place_error
        state.placed.append((symbol, exchange, quantity, limit_price, order_ref))
        return 7, state.order_state

    async def order_states(ib):
        return state.refresh_states

    async def contract_details(ib, symbol):
        if symbol not in state.exchanges:
            return None
        return ibkr.IbContract(
            symbol=symbol, currency=markets.market_for(symbol).currency, primary_exchange=state.exchanges[symbol],
            stock_type=state.stock_types.get(symbol, "COMMON"), liquid_hours=_liquid_hours(state.market_open),
            time_zone_id="UTC",
        )

    monkeypatch.setattr(ibkr, "connect_async", connect_async)
    monkeypatch.setattr(ibkr, "contract_details", contract_details)
    monkeypatch.setattr(ibkr, "connect_trading_async", connect_trading_async)
    monkeypatch.setattr(ibkr, "place_limit_buy", place_limit_buy)
    monkeypatch.setattr(ibkr, "order_states", order_states)
    monkeypatch.setattr(pricing, "stock_price", lambda ticker, currency, rates, clients: state.prices.get(ticker))
    monkeypatch.setattr(pricing, "forex_rate", lambda a, b: state.fx)
    return state


def _connect(users_engine, username):
    with Session(users_engine) as session:
        user_id = session.scalar(select(User.id).where(User.username == username))
        session.add(BrokerConnection(user_id=user_id, host="127.0.0.1", port=4002, client_id=1, account_id=ACCOUNT))
        session.commit()


def _client(make_client, users_engine, username="alice", strategy=STRATEGY, release=True, limits=LIMITS):
    _connect(users_engine, username)
    client = make_client(agent.router, agent_proposals.router, agent_orders.router, username=username)
    assert client.put("/agent/settings", json={**limits, "password": TEST_PASSWORD}).status_code == 200
    assert client.put("/agent/strategy", json=strategy).status_code == 200
    if release:
        assert client.post("/agent/kill-switch", json={"active": False, "password": TEST_PASSWORD}).status_code == 200
    return client


@pytest.fixture
def alice(make_client, users_engine, market):
    return _client(make_client, users_engine)


def _run(client):
    return client.post("/agent/proposals/run")


def test_run_creates_pending_proposal(alice, market):
    response = _run(alice)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending"
    assert (body["symbol"], body["quantity"], body["limit_price"], body["primary_exchange"]) == ("AAPL", 1, 100.5, "NASDAQ")
    assert (body["currency"], body["fx_to_eur"]) == ("USD", 0.9)
    assert body["amount_eur"] == pytest.approx(90.45)
    assert body["violations"] == []
    assert body["reason"] == {"code": "underweight", "params": {"symbol": "AAPL", "current_pct": 0.0, "target_pct": 60.0, "gap_eur": 90.0}}
    created, expires = (datetime.fromisoformat(body[k]) for k in ("created_at", "expires_at"))
    assert expires - created == timedelta(hours=24)
    assert market.ib.disconnected
    audit = alice.get("/agent/audit").json()[0]
    assert audit["event"] == "proposal_created"
    assert audit["details"]["status"] == "pending"


def test_unaffordable_target_is_listed_as_skipped(alice, market):
    market.prices["AAPL"] = 500.0
    body = _run(alice).json()
    assert body["symbol"] == "MSFT"
    assert body["skipped"] == [{"symbol": "AAPL", "currency": "USD", "limit_price": 502.5, "gap_eur": pytest.approx(90.0)}]


def test_kill_switch_blocks_without_contacting_gateway(make_client, users_engine, market):
    client = _client(make_client, users_engine, release=False)
    body = _run(client).json()
    assert body["status"] == "blocked"
    assert body["violations"] == [{"code": "kill_switch", "params": {}}]
    assert market.connects == 0


def test_missing_strategy_is_blocked(make_client, users_engine, market):
    client = _client(make_client, users_engine, strategy={"amount_per_proposal_eur": 0.0, "targets": []})
    body = _run(client).json()
    assert body["status"] == "blocked"
    assert body["violations"] == [{"code": "no_targets", "params": {}}]
    assert market.connects == 0


def test_missing_price_is_blocked(alice, market):
    del market.prices["MSFT"]
    body = _run(alice).json()
    assert body["status"] == "blocked"
    assert body["violations"] == [{"code": "price_missing", "params": {"symbols": ["MSFT"]}}]


def test_unknown_contract_is_blocked(alice, market):
    del market.exchanges["AAPL"]
    assert _run(alice).json()["violations"] == [{"code": "unknown_ticker", "params": {"symbol": "AAPL"}}]


def test_us_etf_is_blocked_by_kid_rule(alice, market):
    market.stock_types["AAPL"] = "ETF"
    body = _run(alice).json()
    assert body["status"] == "blocked"
    assert body["violations"] == [{"code": "kid", "params": {}}]


def test_xetra_target_is_proposed_in_eur(make_client, users_engine, market):
    client = _client(make_client, users_engine, strategy=XETRA_STRATEGY)
    body = _run(client).json()
    assert body["status"] == "pending"
    assert (body["symbol"], body["currency"], body["primary_exchange"], body["fx_to_eur"]) == ("VWCE.DE", "EUR", "IBIS", 1.0)
    assert (body["quantity"], body["limit_price"], body["amount_eur"]) == (1, 100.5, pytest.approx(100.5))


def test_xetra_position_counts_towards_target(make_client, users_engine, market):
    market.positions["VWCE.DE"] = 39.0
    client = _client(make_client, users_engine, strategy=XETRA_STRATEGY)
    body = _run(client).json()
    assert body["status"] == "blocked"
    assert "position_pct" in [v["code"] for v in body["violations"]]


def test_risk_violation_is_blocked(make_client, users_engine, market):
    market.positions["AAPL"] = 25.0
    client = _client(make_client, users_engine, strategy={"amount_per_proposal_eur": 150.0, "targets": [{"symbol": "AAPL", "target_pct": 100.0}]})
    body = _run(client).json()
    assert body["status"] == "blocked"
    assert body["symbol"] == "AAPL"
    assert "position_pct" in [v["code"] for v in body["violations"]]


def test_second_run_while_pending_is_rejected(alice):
    assert _run(alice).status_code == 201
    response = _run(alice)
    assert response.status_code == 409
    assert len(alice.get("/agent/proposals").json()) == 1


def test_blocked_proposal_does_not_prevent_new_run(make_client, users_engine, market):
    client = _client(make_client, users_engine, release=False)
    assert _run(client).json()["status"] == "blocked"
    assert _run(client).status_code == 201


def test_reject_pending_proposal(alice):
    proposal_id = _run(alice).json()["id"]
    response = alice.post(f"/agent/proposals/{proposal_id}/reject")
    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    assert response.json()["decided_at"] is not None
    assert alice.post(f"/agent/proposals/{proposal_id}/reject").status_code == 409
    assert alice.get("/agent/audit").json()[0]["event"] == "proposal_rejected"


def test_cannot_reject_other_users_proposal(alice, make_client, users_engine):
    proposal_id = _run(alice).json()["id"]
    bob = make_client(agent.router, agent_proposals.router, username="bob")
    assert bob.post(f"/agent/proposals/{proposal_id}/reject").status_code == 404
    assert bob.get("/agent/proposals").json() == []


def test_pending_proposal_expires(alice, users_engine):
    proposal_id = _run(alice).json()["id"]
    with Session(users_engine) as session:
        session.execute(update(AgentProposal).values(expires_at=datetime(2000, 1, 1)))
        session.commit()
    assert alice.get("/agent/proposals").json()[0]["status"] == "expired"
    assert alice.post(f"/agent/proposals/{proposal_id}/reject").status_code == 409
    assert _run(alice).status_code == 201


def test_requires_broker_connection(make_client):
    client = make_client(agent.router, agent_proposals.router, username="alice")
    assert _run(client).status_code == 404


def test_unreachable_gateway_stores_nothing(alice, monkeypatch):
    async def unreachable(connection):
        raise OSError("connection refused")

    monkeypatch.setattr(ibkr, "connect_async", unreachable)
    assert _run(alice).status_code == 503
    assert alice.get("/agent/proposals").json() == []


def test_requires_login(make_client):
    assert make_client(agent_proposals.router).get("/agent/proposals").status_code == 401


def _confirm(client, proposal_id):
    return client.post(f"/agent/proposals/{proposal_id}/confirm")


def _violation_codes(response):
    detail = response.json()["detail"]
    assert detail["code"] == "confirm_blocked"
    return [v["code"] for v in detail["params"]["violations"]]


def _statuses(client):
    return [p["status"] for p in client.get("/agent/proposals").json()]


def test_confirm_sends_order(alice, market):
    proposal_id = _run(alice).json()["id"]
    response = _confirm(alice, proposal_id)
    assert response.status_code == 200
    order = response.json()
    assert (order["symbol"], order["quantity"], order["limit_price"], order["status"]) == ("AAPL", 1, 100.5, "Submitted")
    assert order["ib_order_id"] == 7
    assert order["amount_eur"] == pytest.approx(90.45)
    assert market.placed == [("AAPL", "NASDAQ", 1, 100.5, f"calmvest-{order['id']}")]
    assert market.ib.disconnected
    assert _statuses(alice) == ["confirmed"]
    assert alice.get("/agent/orders").json()[0]["id"] == order["id"]
    assert alice.get("/agent/audit").json()[0]["event"] == "order_submitted"


@pytest.mark.parametrize("body, code", [
    (None, "password_required_live_order"), ({}, "password_required_live_order"),
    ({"password": "vale-parool"}, "wrong_password"),
])
def test_live_confirm_requires_password(alice, market, monkeypatch, body, code):
    proposal_id = _run(alice).json()["id"]
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    response = alice.post(f"/agent/proposals/{proposal_id}/confirm", json=body)
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == code
    assert market.placed == []
    assert market.trading_connects == 0
    assert _statuses(alice) == ["pending"]


def test_live_confirm_with_password_sends_order(alice, market, monkeypatch):
    proposal_id = _run(alice).json()["id"]
    monkeypatch.setenv("IB_TRADING_MODE", "live")
    response = alice.post(f"/agent/proposals/{proposal_id}/confirm", json={"password": TEST_PASSWORD})
    assert response.status_code == 200
    assert len(market.placed) == 1


def test_confirm_twice_is_rejected(alice, market):
    proposal_id = _run(alice).json()["id"]
    assert _confirm(alice, proposal_id).status_code == 200
    assert _confirm(alice, proposal_id).status_code == 409
    assert len(market.placed) == 1


def test_closed_market_keeps_proposal_pending(alice, market):
    proposal_id = _run(alice).json()["id"]
    market.market_open = False
    response = _confirm(alice, proposal_id)
    assert response.status_code == 409
    assert _violation_codes(response) == ["market_closed"]
    assert market.placed == []
    assert _statuses(alice) == ["pending"]
    assert alice.get("/agent/audit").json()[0]["event"] == "confirm_blocked"


def test_price_drift_blocks_confirmation(alice, market):
    proposal_id = _run(alice).json()["id"]
    market.prices["AAPL"] = 110.0
    response = _confirm(alice, proposal_id)
    assert response.status_code == 409
    assert "price_deviation" in _violation_codes(response)
    assert market.placed == []


def test_kill_switch_blocks_confirmation_without_gateway(alice, market):
    proposal_id = _run(alice).json()["id"]
    assert alice.post("/agent/kill-switch", json={"active": True}).status_code == 200
    response = _confirm(alice, proposal_id)
    assert response.status_code == 409
    assert _violation_codes(response) == ["kill_switch"]
    assert market.trading_connects == 0


def test_missing_trading_hours_fail_loudly(alice, market):
    proposal_id = _run(alice).json()["id"]
    market.market_open = None
    response = _confirm(alice, proposal_id)
    assert response.status_code == 503
    assert response.json()["detail"] == {"code": "trading_hours_missing", "params": {"symbol": "AAPL"}}
    assert market.placed == []
    assert market.ib.disconnected
    assert _statuses(alice) == ["pending"]


def test_confirm_rechecks_kid_rule(alice, market):
    proposal_id = _run(alice).json()["id"]
    market.stock_types["AAPL"] = "ETF"
    response = _confirm(alice, proposal_id)
    assert response.status_code == 409
    assert "kid" in _violation_codes(response)
    assert market.placed == []


def test_confirm_xetra_order(make_client, users_engine, market):
    client = _client(make_client, users_engine, strategy=XETRA_STRATEGY)
    order = _confirm(client, _run(client).json()["id"]).json()
    assert (order["symbol"], order["currency"], order["amount_eur"]) == ("VWCE.DE", "EUR", pytest.approx(100.5))
    assert market.placed == [("VWCE.DE", "IBIS", 1, 100.5, f"calmvest-{order['id']}")]


def test_failed_placement_is_recorded_and_not_counted(alice, market):
    proposal_id = _run(alice).json()["id"]
    market.place_error = RuntimeError("Contract AAPL could not be qualified")
    assert _confirm(alice, proposal_id).status_code == 502
    order = alice.get("/agent/orders").json()[0]
    assert order["status"] == "Error"
    assert "could not be qualified" in order["message"]
    assert order["amount_eur"] == 0.0


def test_open_orders_count_towards_monthly_limit(make_client, users_engine, market):
    limits = {**LIMITS, "monthly_max_eur": 150.0, "trade_max_eur": 150.0}
    client = _client(make_client, users_engine, limits=limits)
    assert _confirm(client, _run(client).json()["id"]).status_code == 200
    second = _run(client).json()
    assert second["status"] == "blocked"
    assert "monthly_max" in [v["code"] for v in second["violations"]]


def test_refresh_updates_order_status(alice, market):
    order_id = _confirm(alice, _run(alice).json()["id"]).json()["id"]
    market.refresh_states = {
        f"calmvest-{order_id}": ibkr.IbOrderState(status="Filled", filled=1.0, avg_fill_price=100.2, message=""),
    }
    response = alice.post("/agent/orders/refresh")
    assert response.status_code == 200
    order = response.json()[0]
    assert (order["status"], order["filled_quantity"], order["avg_fill_price"]) == ("Filled", 1.0, 100.2)
    assert order["amount_eur"] == pytest.approx(90.45)


def test_orders_are_per_user(alice, make_client):
    _confirm(alice, _run(alice).json()["id"])
    bob = make_client(agent_orders.router, username="bob")
    assert bob.get("/agent/orders").json() == []
