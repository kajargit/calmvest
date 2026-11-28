import os

os.environ.setdefault("SESSION_COOKIE_SECURE", "false")
os.environ.setdefault("AGENT_SCHEDULER_ENABLED", "false")

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from auth import hash_password
from db import get_db, make_engine
from db_models import Base, User
from routers import auth as auth_router

TEST_PASSWORD = "salajane!1"
TEST_USERNAMES = ("alice", "bob")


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
