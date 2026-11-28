import pytest

from conftest import TEST_PASSWORD
from routers import agent

CAPS_ENV = {"AGENT_MAX_TOTAL_EUR": "10000", "AGENT_MAX_MONTHLY_EUR": "1000", "AGENT_MAX_TRADE_EUR": "500"}
LIMITS = {
    "budget_total_eur": 5000.0, "monthly_max_eur": 500.0, "trade_max_eur": 250.0,
    "max_position_pct": 40.0, "max_trades_per_day": 3, "max_price_deviation_pct": 1.0,
}
STRATEGY = {
    "amount_per_proposal_eur": 150.0,
    "targets": [{"symbol": "VOO", "target_pct": 60.0}, {"symbol": "QQQ", "target_pct": 30.0}, {"symbol": "GLD", "target_pct": 10.0}],
}


@pytest.fixture(autouse=True)
def caps_env(monkeypatch):
    for name, value in CAPS_ENV.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def alice(make_client):
    client = make_client(agent.router, username="alice")
    assert client.put("/agent/settings", json={**LIMITS, "password": TEST_PASSWORD}).status_code == 200
    return client


def _strategy_events(client) -> list[dict]:
    return [e for e in client.get("/agent/audit").json() if e["event"] == "strategy_changed"]


def test_new_strategy_is_empty(alice):
    assert alice.get("/agent/strategy").json() == {"amount_per_proposal_eur": 0.0, "targets": []}


def test_requires_login(make_client):
    assert make_client(agent.router).get("/agent/strategy").status_code == 401


def test_save_strategy(alice):
    response = alice.put("/agent/strategy", json=STRATEGY)
    assert response.status_code == 200
    assert response.json() == STRATEGY
    assert alice.get("/agent/strategy").json() == STRATEGY
    entry = _strategy_events(alice)[0]
    assert entry["details"]["amount_per_proposal_eur"] == [0.0, 150.0]
    assert entry["details"]["targets"] == [{}, {"VOO": 60.0, "QQQ": 30.0, "GLD": 10.0}]


def test_symbols_are_normalized(alice):
    body = {"amount_per_proposal_eur": 100.0, "targets": [{"symbol": " brk.b ", "target_pct": 100.0}]}
    assert alice.put("/agent/strategy", json=body).json()["targets"] == [{"symbol": "BRK.B", "target_pct": 100.0}]


def test_xetra_symbols_are_accepted(alice):
    body = {"amount_per_proposal_eur": 100.0, "targets": [{"symbol": "vwce.de", "target_pct": 70.0}, {"symbol": "AAPL", "target_pct": 30.0}]}
    assert [t["symbol"] for t in alice.put("/agent/strategy", json=body).json()["targets"]] == ["VWCE.DE", "AAPL"]


def test_update_replaces_targets(alice):
    assert alice.put("/agent/strategy", json=STRATEGY).status_code == 200
    updated = {"amount_per_proposal_eur": 150.0, "targets": [{"symbol": "VOO", "target_pct": 70.0}, {"symbol": "IEMG", "target_pct": 30.0}]}
    response = alice.put("/agent/strategy", json=updated)
    assert response.status_code == 200
    assert response.json() == updated
    assert "amount_per_proposal_eur" not in _strategy_events(alice)[0]["details"]


def test_empty_targets_are_allowed(alice):
    assert alice.put("/agent/strategy", json=STRATEGY).status_code == 200
    assert alice.put("/agent/strategy", json={"amount_per_proposal_eur": 0.0, "targets": []}).json()["targets"] == []


def test_unchanged_strategy_writes_no_audit(alice):
    assert alice.put("/agent/strategy", json=STRATEGY).status_code == 200
    assert alice.put("/agent/strategy", json=STRATEGY).status_code == 200
    assert len(_strategy_events(alice)) == 1


@pytest.mark.parametrize("targets, code", [
    ([{"symbol": "VOO", "target_pct": 60.0}, {"symbol": "QQQ", "target_pct": 30.0}], "targets_total"),
    ([{"symbol": "VOO", "target_pct": 50.0}, {"symbol": "voo", "target_pct": 50.0}], "duplicate_symbol"),
    ([{"symbol": "TSM1T.TL", "target_pct": 100.0}], "invalid_symbol"),
    ([{"symbol": "", "target_pct": 100.0}], "invalid_symbol"),
    ([{"symbol": "V.DE", "target_pct": 100.0}], "invalid_symbol"),
    ([{"symbol": "VOO", "target_pct": 0.0}, {"symbol": "QQQ", "target_pct": 100.0}], "invalid_target_pct"),
    ([{"symbol": "VOO", "target_pct": 120.0}, {"symbol": "QQQ", "target_pct": -20.0}], "invalid_target_pct"),
])
def test_invalid_targets_are_rejected(alice, targets, code):
    response = alice.put("/agent/strategy", json={"amount_per_proposal_eur": 100.0, "targets": targets})
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == code
    assert alice.get("/agent/strategy").json()["targets"] == []


@pytest.mark.parametrize("amount, code", [(-1.0, "invalid_amount"), (251.0, "amount_above_trade_max")])
def test_invalid_amount_is_rejected(alice, amount, code):
    response = alice.put("/agent/strategy", json={**STRATEGY, "amount_per_proposal_eur": amount})
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == code


def test_amount_respects_server_cap(alice, monkeypatch):
    monkeypatch.setenv("AGENT_MAX_TRADE_EUR", "100")
    response = alice.put("/agent/strategy", json=STRATEGY)
    assert response.status_code == 422
    assert response.json()["detail"] == {"code": "amount_above_trade_max", "params": {"limit_eur": 100.0}}


def test_strategy_is_per_user(alice, make_client):
    assert alice.put("/agent/strategy", json=STRATEGY).status_code == 200
    bob = make_client(agent.router, username="bob")
    assert bob.get("/agent/strategy").json()["targets"] == []
