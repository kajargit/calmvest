import asyncio
import re

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import main
from db import get_db
from main import app

PUBLIC_PATHS = {"/", "/auth/login", "/auth/logout", "/auth/setup"}


def _protected_routes() -> list[tuple[str, str]]:
    return [
        (method, route.path)
        for route in app.routes
        if isinstance(route, APIRoute) and route.path not in PUBLIC_PATHS
        for method in sorted(route.methods)
    ]


class IdleScheduler:
    async def run_forever(self) -> None:
        await asyncio.Event().wait()


@pytest.fixture
def client(users_engine, monkeypatch):
    monkeypatch.setattr(main, "AgentScheduler", IdleScheduler)

    def override_get_db():
        with Session(users_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_routes_are_discovered():
    paths = {path for _method, path in _protected_routes()}
    assert {"/search", "/stocks/{ticker}/quote", "/watchlist", "/portfolio", "/metals"} <= paths


@pytest.mark.parametrize("method, path", _protected_routes())
def test_every_non_public_endpoint_requires_login(client, method, path):
    concrete_path = re.sub(r"\{[^}]+\}", "x", path)
    response = client.request(method, concrete_path)
    assert response.status_code == 401, f"{method} {path} -> {response.status_code}"


def test_root_is_public(client):
    assert client.get("/").status_code == 200
