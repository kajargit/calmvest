import os

for name, value in {
    "SESSION_COOKIE_SECURE": "false",
    "DATABASE_URL": "sqlite://",
    "IB_TRADING_MODE": "paper",
    "AGENT_MAX_TOTAL_EUR": "10000",
    "AGENT_MAX_MONTHLY_EUR": "1000",
    "AGENT_MAX_TRADE_EUR": "500",
}.items():
    os.environ.setdefault(name, value)

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import hash_password
from db import get_db, make_engine
from db_models import Base, User, UserApiKey
from routers import auth as auth_router

TEST_PASSWORD = "salajane!1"
TEST_USERNAMES = ("alice", "bob")
TEST_FINNHUB_KEY = "test-finnhub-key"
TEST_ANTHROPIC_KEY = "test-anthropic-key"


@pytest.fixture
def users_engine(tmp_path):
    engine = make_engine(f"sqlite:///{(tmp_path / 'users.db').as_posix()}")
    Base.metadata.create_all(engine)
    password_hash = hash_password(TEST_PASSWORD)
    with Session(engine) as session:
        session.add_all(User(username=name, password_hash=password_hash) for name in TEST_USERNAMES)
        session.commit()
    yield engine
    engine.dispose()


def _add_api_keys(engine, provider: str, api_key: str) -> None:
    with Session(engine) as session:
        for user in session.scalars(select(User)):
            session.add(UserApiKey(user_id=user.id, provider=provider, api_key=api_key))
        session.commit()


@pytest.fixture
def finnhub_keys(users_engine):
    _add_api_keys(users_engine, "finnhub", TEST_FINNHUB_KEY)


@pytest.fixture
def anthropic_keys(users_engine):
    _add_api_keys(users_engine, "anthropic", TEST_ANTHROPIC_KEY)


@pytest.fixture
def make_client(users_engine):
    clients: list[TestClient] = []

    def override_get_db():
        with Session(users_engine) as session:
            yield session

    def factory(*routers, username: str | None = None) -> TestClient:
        app = FastAPI()
        app.include_router(auth_router.router)
        for router in routers:
            app.include_router(router)
        app.dependency_overrides[get_db] = override_get_db
        client = TestClient(app)
        clients.append(client)
        if username is not None:
            response = client.post("/auth/login", json={"username": username, "password": TEST_PASSWORD})
            assert response.status_code == 200
        return client

    yield factory
    for client in clients:
        client.close()
