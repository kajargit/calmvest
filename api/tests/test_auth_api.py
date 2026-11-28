import hashlib
from datetime import datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from auth import hash_password
from db import get_db, make_engine
from db_models import Base, User, UserSession
from routers import auth as auth_router

PASSWORD = "salajane!1"
START = datetime(2026, 11, 26, 12, 0, 0)


class Clock:
    def __init__(self) -> None:
        self.now = START

    def advance(self, delta: timedelta) -> None:
        self.now += delta


@pytest.fixture
def clock(monkeypatch):
    clock = Clock()
    monkeypatch.setattr(auth_router, "_utcnow", lambda: clock.now)
    return clock


@pytest.fixture
def engine(tmp_path):
    engine = make_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User(username="alice", password_hash=hash_password(PASSWORD)))
        session.commit()
    yield engine
    engine.dispose()


@pytest.fixture
def client(engine, clock):
    app = FastAPI()
    app.include_router(auth_router.router)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client


def _login(client: TestClient, username: str = "alice", password: str = PASSWORD):
    return client.post("/auth/login", json={"username": username, "password": password})


def _sessions(engine) -> list[UserSession]:
    with Session(engine) as session:
        return list(session.scalars(select(UserSession)))


def test_login_sets_httponly_session_cookie(client):
    response = _login(client)
    assert response.status_code == 200
    assert response.json()["username"] == "alice"
    cookie_header = response.headers["set-cookie"].lower()
    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header
    assert "max-age=3600" in cookie_header
    assert client.get("/auth/me").json()["username"] == "alice"


def test_language_defaults_to_estonian(client):
    assert _login(client).json()["language"] == "et"
    assert client.get("/auth/me").json()["language"] == "et"


def test_language_can_be_changed(client):
    _login(client)
    response = client.put("/auth/me/language", json={"language": "en"})
    assert response.status_code == 200
    assert response.json()["language"] == "en"
    assert client.get("/auth/me").json()["language"] == "en"


@pytest.mark.parametrize("language", ["de", "", "EN", None])
def test_unsupported_language_is_rejected(client, language):
    _login(client)
    assert client.put("/auth/me/language", json={"language": language}).status_code == 422
    assert client.get("/auth/me").json()["language"] == "et"


def test_language_change_requires_login(client):
    assert client.put("/auth/me/language", json={"language": "en"}).status_code == 401


def test_session_token_is_stored_only_as_hash(client, engine):
    _login(client)
    token = client.cookies["session"]
    [stored] = _sessions(engine)
    assert stored.token_hash != token
    assert stored.token_hash == hashlib.sha256(token.encode()).hexdigest()


@pytest.mark.parametrize("username, password", [("alice", "vale!parool"), ("olematu", PASSWORD)])
def test_failed_login_gives_same_error_and_no_cookie(client, engine, username, password):
    response = _login(client, username, password)
    assert response.status_code == 401
    assert response.json()["detail"] == {"code": "invalid_credentials", "params": {}}
    assert "set-cookie" not in response.headers
    assert _sessions(engine) == []


def test_me_without_cookie_is_unauthorized(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_unknown_token_is_unauthorized(client):
    client.cookies.set("session", "olematu-token")
    assert client.get("/auth/me").status_code == 401


def test_session_expires_after_idle_timeout(client, clock):
    _login(client)
    clock.advance(timedelta(minutes=61))
    assert client.get("/auth/me").status_code == 401


def test_activity_extends_session(client, clock, engine):
    _login(client)
    clock.advance(timedelta(minutes=50))
    assert client.get("/auth/me").status_code == 200
    clock.advance(timedelta(minutes=50))
    response = client.get("/auth/me")
    assert response.status_code == 200
    assert "max-age=3600" in response.headers["set-cookie"].lower()
    [stored] = _sessions(engine)
    assert stored.expires_at == clock.now + timedelta(hours=1)


def test_session_is_not_rewritten_within_refresh_interval(client, clock, engine):
    _login(client)
    [before] = _sessions(engine)
    clock.advance(timedelta(minutes=2))
    response = client.get("/auth/me")
    assert response.status_code == 200
    assert "set-cookie" not in response.headers
    [after] = _sessions(engine)
    assert after.expires_at == before.expires_at


def test_session_ends_at_max_age_despite_activity(client, clock):
    _login(client)
    max_end = START + timedelta(days=3)
    while clock.now + timedelta(minutes=50) < max_end:
        clock.advance(timedelta(minutes=50))
        assert client.get("/auth/me").status_code == 200
    clock.now = max_end
    assert client.get("/auth/me").status_code == 401


def test_logout_deletes_session(client, engine):
    _login(client)
    response = client.post("/auth/logout")
    assert response.status_code == 204
    assert _sessions(engine) == []
    assert client.get("/auth/me").status_code == 401


def test_login_removes_users_expired_sessions(client, engine):
    with Session(engine) as session:
        user_id = session.scalar(select(User.id))
        session.add(UserSession(
            token_hash="vana", user_id=user_id,
            created_at=START - timedelta(days=5), expires_at=START - timedelta(days=4),
        ))
        session.commit()
    _login(client)
    with Session(engine) as session:
        assert session.get(UserSession, "vana") is None
        assert session.scalar(select(func.count()).select_from(UserSession)) == 1


@pytest.mark.parametrize("value", [None, "", "yes", "True"])
def test_invalid_cookie_secure_setting_fails_loudly(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("SESSION_COOKIE_SECURE", raising=False)
    else:
        monkeypatch.setenv("SESSION_COOKIE_SECURE", value)
    with pytest.raises(RuntimeError, match="SESSION_COOKIE_SECURE"):
        auth_router._cookie_secure()


@pytest.mark.parametrize("value, expected", [("true", True), ("false", False)])
def test_valid_cookie_secure_setting(monkeypatch, value, expected):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", value)
    assert auth_router._cookie_secure() is expected


@pytest.fixture
def empty_client(tmp_path, clock):
    engine = make_engine(f"sqlite:///{(tmp_path / 'empty.db').as_posix()}")
    Base.metadata.create_all(engine)
    app = FastAPI()
    app.include_router(auth_router.router)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        client.engine = engine
        yield client
    engine.dispose()


def _setup(client, username="omanik", password=PASSWORD, language="en"):
    return client.post("/auth/setup", json={"username": username, "password": password, "language": language})


def test_empty_database_needs_setup(empty_client):
    assert empty_client.get("/auth/setup").json() == {"needs_setup": True}


def test_setup_creates_user_and_signs_in(empty_client):
    response = _setup(empty_client)
    assert response.status_code == 201
    assert (response.json()["username"], response.json()["language"]) == ("omanik", "en")
    assert empty_client.get("/auth/me").json()["username"] == "omanik"
    assert empty_client.get("/auth/setup").json() == {"needs_setup": False}


def test_setup_is_refused_once_a_user_exists(empty_client):
    assert _setup(empty_client).status_code == 201
    response = _setup(empty_client, username="bob")
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "setup_done"
    with Session(empty_client.engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 1


def test_existing_installation_does_not_need_setup(client):
    assert client.get("/auth/setup").json() == {"needs_setup": False}
    assert _setup(client, username="sissetungija").status_code == 409


@pytest.mark.parametrize("password, code", [("lühike!", "password_too_short"), ("pikkparool1", "password_needs_special")])
def test_setup_rejects_weak_password(empty_client, password, code):
    response = _setup(empty_client, password=password)
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == code
    assert empty_client.get("/auth/setup").json() == {"needs_setup": True}


@pytest.mark.parametrize("username", ["", " omanik", "x" * 51])
def test_setup_rejects_invalid_username(empty_client, username):
    assert _setup(empty_client, username=username).status_code == 422
