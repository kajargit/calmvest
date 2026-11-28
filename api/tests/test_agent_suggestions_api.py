from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models import BrokerConnection, User
from routers import agent, agent_suggestions
from services import allocation_ai, ibkr, markets
from services.allocation_ai import AllocationAIError, Candidate, FinalAllocation, FinalTarget

CAPS_ENV = {"AGENT_MAX_TOTAL_EUR": "10000", "AGENT_MAX_MONTHLY_EUR": "1000", "AGENT_MAX_TRADE_EUR": "500"}
REQUEST = {"horizon_years": 15, "risk_level": 3, "bonds_allowed": True, "preferences": "laiad fondid"}


class FakeIB:
    def disconnect(self):
        pass


@pytest.fixture(autouse=True)
def environment(monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "paper")
    for name, value in CAPS_ENV.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def ai(monkeypatch, anthropic_keys):
    state = SimpleNamespace(
        candidates=[Candidate(symbol="VWCE.DE", reason="maailm"), Candidate(symbol="VAGF.DE", reason="võlakirjad"),
                    Candidate(symbol="XYZQ", reason="tundmatu"), Candidate(symbol="VT", reason="USA fond")],
        final=FinalAllocation(
            targets=[FinalTarget(symbol="VWCE.DE", target_pct=70, reason="kasv"), FinalTarget(symbol="VAGF.DE", target_pct=30, reason="stabiilsus")],
            summary="Tasakaalus jaotus.", risks=["Turulangus"],
        ),
        known={"VWCE.DE": "IBIS", "VAGF.DE": "IBIS", "VT": "ARCA"},
        research_calls=[], deep_calls=0, error=None,
    )

    def ask_candidates(client, answers):
        if state.error:
            raise state.error
        return state.candidates

    def research(symbol, clients):
        state.research_calls.append(symbol)
        return {"symbol": symbol, "currency": "EUR", "price": 100.0}

    def deep_research(client, answers, candidates):
        state.deep_calls += 1
        return "veebi kokkuvõte"

    async def connect_async(connection):
        return FakeIB()

    async def contract_details(ib, symbol):
        exchange = state.known.get(symbol)
        if exchange is None:
            return None
        return ibkr.IbContract(
            symbol=symbol, currency=markets.market_for(symbol).currency, primary_exchange=exchange, stock_type="ETF",
            liquid_hours="", time_zone_id="UTC",
        )

    monkeypatch.setattr(allocation_ai, "ask_candidates", ask_candidates)
    monkeypatch.setattr(allocation_ai, "research", research)
    monkeypatch.setattr(allocation_ai, "deep_research", deep_research)
    monkeypatch.setattr(allocation_ai, "ask_allocation", lambda client, answers, candidates, data, notes: state.final)
    monkeypatch.setattr(ibkr, "connect_async", connect_async)
    monkeypatch.setattr(ibkr, "contract_details", contract_details)
    return state


def _connect(users_engine, username="alice"):
    with Session(users_engine) as session:
        user_id = session.scalar(select(User.id).where(User.username == username))
        session.add(BrokerConnection(user_id=user_id, host="127.0.0.1", port=4002, client_id=1, account_id="DU123"))
        session.commit()


@pytest.fixture
def alice(make_client, users_engine, ai):
    _connect(users_engine)
    return make_client(agent.router, agent_suggestions.router, username="alice")


def _suggest(client, **extra):
    return client.post("/agent/strategy/suggestions", json={**REQUEST, **extra})


def test_suggestion_is_built_from_verified_candidates(alice, ai):
    response = _suggest(alice)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending"
    assert body["model"] == "claude-opus-5-5"
    assert [(t["symbol"], t["target_pct"], t["reason"]) for t in body["targets"]] == [("VWCE.DE", 70, "kasv"), ("VAGF.DE", 30, "stabiilsus")]
    assert body["dropped"] == [
        {"symbol": "XYZQ", "reason": {"code": "unknown_ticker_short", "params": {}}},
        {"symbol": "VT", "reason": {"code": "kid_short", "params": {}}},
    ]
    assert ai.research_calls == ["VWCE.DE", "VAGF.DE"]
    assert ai.deep_calls == 0
    assert body["web_notes"] is None
    assert alice.get("/agent/strategy").json()["targets"] == []
    assert alice.get("/agent/audit").json()[0]["event"] == "strategy_suggested"


def test_deep_research_adds_web_notes(alice, ai):
    body = _suggest(alice, deep_research=True).json()
    assert ai.deep_calls == 1
    assert body["web_notes"] == "veebi kokkuvõte"


def test_apply_replaces_strategy_targets(alice):
    suggestion_id = _suggest(alice).json()["id"]
    response = alice.post(f"/agent/strategy/suggestions/{suggestion_id}/apply")
    assert response.status_code == 200
    assert response.json()["targets"] == [{"symbol": "VWCE.DE", "target_pct": 70.0}, {"symbol": "VAGF.DE", "target_pct": 30.0}]
    entry = alice.get("/agent/audit").json()[0]
    assert entry["event"] == "strategy_changed"
    assert entry["details"]["source"] == "ai"
    assert alice.get("/agent/strategy/suggestions/latest").json()["status"] == "applied"
    assert alice.post(f"/agent/strategy/suggestions/{suggestion_id}/apply").status_code == 409


def test_discard_keeps_strategy(alice):
    suggestion_id = _suggest(alice).json()["id"]
    assert alice.post(f"/agent/strategy/suggestions/{suggestion_id}/discard").json()["status"] == "discarded"
    assert alice.get("/agent/strategy").json()["targets"] == []


def test_new_suggestion_replaces_pending_one(alice):
    first = _suggest(alice).json()["id"]
    _suggest(alice)
    assert alice.post(f"/agent/strategy/suggestions/{first}/apply").status_code == 409


def test_unverified_allocation_is_rejected(alice, ai):
    ai.final = FinalAllocation(targets=[FinalTarget(symbol="XYZQ", target_pct=100, reason="")], summary="", risks=[])
    response = _suggest(alice)
    assert response.status_code == 502
    assert response.json()["detail"] == {"code": "ai_unverified_tickers", "params": {"symbols": ["XYZQ"]}}
    assert alice.get("/agent/strategy/suggestions/latest").json() is None


def test_no_verified_candidates_fails(alice, ai):
    ai.known = {}
    response = _suggest(alice)
    assert response.status_code == 502
    assert response.json()["detail"]["code"] == "no_valid_candidates"


def test_ai_refusal_is_reported(alice, ai):
    ai.error = AllocationAIError("ai_refused")
    response = _suggest(alice)
    assert response.status_code == 502
    assert response.json()["detail"]["code"] == "ai_refused"


@pytest.mark.parametrize("field, value", [("risk_level", 6), ("horizon_years", 0), ("preferences", "x" * 501)])
def test_invalid_answers_are_rejected(alice, field, value):
    assert _suggest(alice, **{field: value}).status_code == 422


def test_suggestions_are_per_user(alice, make_client):
    suggestion_id = _suggest(alice).json()["id"]
    bob = make_client(agent_suggestions.router, username="bob")
    assert bob.get("/agent/strategy/suggestions/latest").json() is None
    assert bob.post(f"/agent/strategy/suggestions/{suggestion_id}/apply").status_code == 404


def test_requires_broker_connection(make_client, ai):
    client = make_client(agent_suggestions.router, username="alice")
    assert _suggest(client).status_code == 404
