from types import SimpleNamespace

import anthropic
import finnhub
import httpx
import pytest
import requests

from conftest import TEST_PASSWORD
from routers import settings
from services import api_keys

FINNHUB_KEY = "finnhub-key-a1b2"
ANTHROPIC_KEY = "sk-ant-test-c3d4"


@pytest.fixture
def alice(make_client):
    return make_client(settings.router, username="alice")


@pytest.fixture
def bob(make_client):
    return make_client(settings.router, username="bob")


@pytest.fixture
def checked(monkeypatch):
    calls = []

    def fake_check(provider, api_key):
        calls.append((provider, api_key))

    monkeypatch.setattr(api_keys, "check_key", fake_check)
    return calls


def _put(client, provider="finnhub", api_key=FINNHUB_KEY, password=TEST_PASSWORD):
    return client.put(f"/settings/api-keys/{provider}", json={"api_key": api_key, "password": password})


def _statuses(client) -> dict[str, dict]:
    response = client.get("/settings/api-keys")
    assert response.status_code == 200
    return {item["provider"]: item for item in response.json()}


def _audit(client) -> list[dict]:
    response = client.get("/settings/audit")
    assert response.status_code == 200
    return response.json()


def _raise_on_check(monkeypatch, error):
    def fake_check(provider, api_key):
        raise error

    monkeypatch.setattr(api_keys, "check_key", fake_check)


def test_new_user_has_no_keys(alice):
    statuses = _statuses(alice)
    assert set(statuses) == {"finnhub", "anthropic"}
    assert all(not s["configured"] and s["last4"] is None for s in statuses.values())


def test_saving_key_shows_only_last4_and_writes_audit(alice):
    response = _put(alice)
    assert response.status_code == 200
    body = response.json()
    assert body["configured"] is True
    assert body["last4"] == "a1b2"
    assert FINNHUB_KEY not in response.text
    assert FINNHUB_KEY not in alice.get("/settings/api-keys").text
    [entry] = _audit(alice)
    assert entry["event"] == "api_key_changed"
    assert entry["details"] == {"provider": "finnhub", "old_last4": None, "new_last4": "a1b2"}


def test_updating_key_records_old_and_new_last4(alice):
    assert _put(alice).status_code == 200
    assert _put(alice, api_key="finnhub-key-zz99").status_code == 200
    assert _statuses(alice)["finnhub"]["last4"] == "zz99"
    assert _audit(alice)[0]["details"] == {"provider": "finnhub", "old_last4": "a1b2", "new_last4": "zz99"}


def test_unchanged_key_writes_no_audit(alice):
    assert _put(alice).status_code == 200
    assert _put(alice).status_code == 200
    assert len(_audit(alice)) == 1


def test_providers_are_stored_separately(alice):
    assert _put(alice, "anthropic", ANTHROPIC_KEY).status_code == 200
    statuses = _statuses(alice)
    assert statuses["anthropic"]["last4"] == "c3d4"
    assert statuses["finnhub"]["configured"] is False


@pytest.mark.parametrize("password, code", [
    (None, "password_required_api_key"), ("", "password_required_api_key"), ("vale-parool!", "wrong_password"),
])
def test_saving_key_without_valid_password_is_rejected(alice, password, code):
    response = _put(alice, password=password)
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == code
    assert _statuses(alice)["finnhub"]["configured"] is False
    assert _audit(alice) == []


@pytest.mark.parametrize("api_key", ["", "has space", "x" * 501])
def test_invalid_key_value_is_rejected(alice, api_key):
    assert _put(alice, api_key=api_key).status_code == 422
    assert _statuses(alice)["finnhub"]["configured"] is False


def test_unknown_provider_is_rejected(alice):
    assert _put(alice, provider="openai").status_code == 422
    assert alice.post("/settings/api-keys/openai/check").status_code == 422


def test_keys_and_audit_are_per_user(alice, bob):
    assert _put(alice).status_code == 200
    assert _statuses(bob)["finnhub"]["configured"] is False
    assert _audit(bob) == []


def test_requires_login(make_client):
    client = make_client(settings.router)
    assert client.get("/settings/api-keys").status_code == 401
    assert _put(client).status_code == 401
    assert client.get("/settings/audit").status_code == 401


def test_check_uses_stored_key(alice, checked):
    assert _put(alice).status_code == 200
    assert alice.post("/settings/api-keys/finnhub/check").status_code == 204
    assert checked == [("finnhub", FINNHUB_KEY)]


def test_check_without_key_is_404(alice, checked):
    response = alice.post("/settings/api-keys/anthropic/check")
    assert response.status_code == 404
    assert response.json()["detail"] == {"code": "api_key_missing", "params": {"provider": "anthropic"}}
    assert checked == []


@pytest.mark.parametrize("error, status, code", [
    (api_keys.ApiKeyRejected(), 422, "api_key_invalid"),
    (api_keys.ProviderUnreachable(), 503, "provider_unreachable"),
])
def test_check_failures_are_reported(alice, monkeypatch, error, status, code):
    assert _put(alice).status_code == 200
    _raise_on_check(monkeypatch, error)
    response = alice.post("/settings/api-keys/finnhub/check")
    assert response.status_code == status
    assert response.json()["detail"]["code"] == code


def _finnhub_api_error(status_code):
    response = SimpleNamespace(status_code=status_code, json=lambda: {"error": "x"}, text="x")
    return finnhub.FinnhubAPIException(response)


def _fake_finnhub(error):
    class FakeFinnhub:
        def __init__(self, api_key):
            self.api_key = api_key

        def quote(self, symbol):
            if error:
                raise error
            return {"c": 1.0}

        def close(self):
            pass

    return FakeFinnhub


@pytest.mark.parametrize("error, expected", [
    (None, None),
    (_finnhub_api_error(401), api_keys.ApiKeyRejected),
    (_finnhub_api_error(403), api_keys.ApiKeyRejected),
    (_finnhub_api_error(500), api_keys.ProviderUnreachable),
    (requests.ConnectionError("down"), api_keys.ProviderUnreachable),
])
def test_finnhub_check_maps_errors(monkeypatch, error, expected):
    monkeypatch.setattr(finnhub, "Client", _fake_finnhub(error))
    if expected is None:
        api_keys.check_finnhub(FINNHUB_KEY)
    else:
        with pytest.raises(expected):
            api_keys.check_finnhub(FINNHUB_KEY)


def _anthropic_status_error(cls, status_code):
    request = httpx.Request("GET", "https://api.anthropic.com/v1/models")
    return cls("x", response=httpx.Response(status_code, request=request), body=None)


def _fake_anthropic(error):
    class FakeAnthropic:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            self.models = self

        def list(self, **kwargs):
            if error:
                raise error
            return []

        def close(self):
            pass

    return FakeAnthropic


@pytest.mark.parametrize("error, expected", [
    (None, None),
    (_anthropic_status_error(anthropic.AuthenticationError, 401), api_keys.ApiKeyRejected),
    (_anthropic_status_error(anthropic.PermissionDeniedError, 403), api_keys.ApiKeyRejected),
    (_anthropic_status_error(anthropic.InternalServerError, 500), api_keys.ProviderUnreachable),
    (anthropic.APIConnectionError(request=httpx.Request("GET", "https://api.anthropic.com")), api_keys.ProviderUnreachable),
])
def test_anthropic_check_maps_errors(monkeypatch, error, expected):
    monkeypatch.setattr(anthropic, "Anthropic", _fake_anthropic(error))
    if expected is None:
        api_keys.check_anthropic(ANTHROPIC_KEY)
    else:
        with pytest.raises(expected):
            api_keys.check_anthropic(ANTHROPIC_KEY)


def test_automatic_proposals_are_off_for_new_user(alice):
    response = alice.get("/settings/agent")
    assert response.status_code == 200
    assert response.json() == {"auto_proposals": False}


def test_enabling_automatic_proposals_writes_audit(alice):
    response = alice.put("/settings/agent", json={"auto_proposals": True})
    assert response.json() == {"auto_proposals": True}
    assert alice.get("/settings/agent").json() == {"auto_proposals": True}
    [entry] = _audit(alice)
    assert (entry["event"], entry["details"]) == ("auto_proposals_changed", {"old": False, "new": True})


def test_unchanged_automatic_proposals_write_no_audit(alice):
    assert alice.put("/settings/agent", json={"auto_proposals": False}).status_code == 200
    assert _audit(alice) == []


@pytest.mark.parametrize("body", [{}, {"auto_proposals": "maybe"}])
def test_invalid_automatic_proposals_value_is_rejected(alice, body):
    assert alice.put("/settings/agent", json=body).status_code == 422
    assert alice.get("/settings/agent").json() == {"auto_proposals": False}


def test_automatic_proposals_are_per_user(alice, bob):
    assert alice.put("/settings/agent", json={"auto_proposals": True}).status_code == 200
    assert bob.get("/settings/agent").json() == {"auto_proposals": False}
