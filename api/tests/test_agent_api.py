import pytest

from conftest import TEST_PASSWORD
from routers import agent

CAPS_ENV = {"AGENT_MAX_TOTAL_EUR": "10000", "AGENT_MAX_MONTHLY_EUR": "1000", "AGENT_MAX_TRADE_EUR": "500"}
LIMITS = {
    "budget_total_eur": 5000.0, "monthly_max_eur": 500.0, "trade_max_eur": 250.0,
    "max_position_pct": 40.0, "max_trades_per_day": 3, "max_price_deviation_pct": 1.0,
}


@pytest.fixture(autouse=True)
def caps_env(monkeypatch):
    for name, value in CAPS_ENV.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def alice(make_client):
    return make_client(agent.router, username="alice")


@pytest.fixture
def bob(make_client):
    return make_client(agent.router, username="bob")


def _set(client, limits=LIMITS, password=TEST_PASSWORD):
    return client.put("/agent/settings", json={**limits, "password": password})


def _audit(client) -> list[dict]:
    response = client.get("/agent/audit")
    assert response.status_code == 200
    return response.json()


def test_new_settings_are_disabled(alice):
    body = alice.get("/agent/settings").json()
    assert body["kill_switch"] is True
    assert body["budget_total_eur"] == 0
    assert body["caps"] == {"total_eur": 10000.0, "monthly_eur": 1000.0, "trade_eur": 500.0}


def test_requires_login(make_client):
    assert make_client(agent.router).get("/agent/settings").status_code == 401


def test_raising_limits_with_password(alice):
    response = _set(alice)
    assert response.status_code == 200
    assert response.json()["trade_max_eur"] == 250.0
    entry = _audit(alice)[0]
    assert entry["event"] == "settings_changed"
    assert entry["details"]["trade_max_eur"] == [0.0, 250.0]


@pytest.mark.parametrize("password, code", [(None, "password_required_raise"), ("vale-parool!", "wrong_password")])
def test_raising_limits_without_valid_password_is_rejected(alice, password, code):
    response = _set(alice, password=password)
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == code
    assert alice.get("/agent/settings").json()["trade_max_eur"] == 0
    assert _audit(alice) == []


def test_lowering_limits_needs_no_password(alice):
    assert _set(alice).status_code == 200
    lower = {**LIMITS, "trade_max_eur": 100.0}
    response = _set(alice, limits=lower, password=None)
    assert response.status_code == 200
    assert response.json()["trade_max_eur"] == 100.0


def test_mixed_change_with_any_raise_needs_password(alice):
    assert _set(alice).status_code == 200
    mixed = {**LIMITS, "trade_max_eur": 100.0, "max_trades_per_day": 5}
    assert _set(alice, limits=mixed, password=None).status_code == 403


@pytest.mark.parametrize("field, value", [
    ("budget_total_eur", 10001.0), ("monthly_max_eur", 1500.0), ("trade_max_eur", 501.0),
])
def test_value_over_server_cap_is_rejected(alice, field, value):
    response = _set(alice, limits={**LIMITS, field: value})
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "limit_above_cap"
    assert response.json()["detail"]["params"]["field"] == field


@pytest.mark.parametrize("field, value", [("max_position_pct", 101.0), ("trade_max_eur", -1.0), ("max_trades_per_day", -1)])
def test_invalid_values_are_rejected(alice, field, value):
    assert _set(alice, limits={**LIMITS, field: value}).status_code == 422


def test_unchanged_settings_write_no_audit(alice):
    assert _set(alice).status_code == 200
    assert _set(alice, password=None).status_code == 200
    assert len(_audit(alice)) == 1


def test_settings_are_per_user(alice, bob):
    assert _set(alice).status_code == 200
    assert bob.get("/agent/settings").json()["trade_max_eur"] == 0
    assert _audit(bob) == []


def test_releasing_kill_switch_needs_password(alice):
    missing = alice.post("/agent/kill-switch", json={"active": False})
    assert missing.status_code == 403
    assert missing.json()["detail"]["code"] == "password_required_release"
    wrong = alice.post("/agent/kill-switch", json={"active": False, "password": "vale-parool!"})
    assert wrong.status_code == 403
    assert wrong.json()["detail"]["code"] == "wrong_password"
    assert alice.get("/agent/settings").json()["kill_switch"] is True
    response = alice.post("/agent/kill-switch", json={"active": False, "password": TEST_PASSWORD})
    assert response.status_code == 200
    assert response.json()["kill_switch"] is False
    assert _audit(alice)[0]["event"] == "kill_switch_off"


def test_engaging_kill_switch_needs_no_password(alice):
    alice.post("/agent/kill-switch", json={"active": False, "password": TEST_PASSWORD})
    response = alice.post("/agent/kill-switch", json={"active": True})
    assert response.status_code == 200
    assert response.json()["kill_switch"] is True
    assert [e["event"] for e in _audit(alice)] == ["kill_switch_on", "kill_switch_off"]


def test_missing_server_caps_fail_loudly(alice, monkeypatch):
    monkeypatch.delenv("AGENT_MAX_TRADE_EUR")
    with pytest.raises(RuntimeError, match="AGENT_MAX_TRADE_EUR"):
        alice.get("/agent/settings")
