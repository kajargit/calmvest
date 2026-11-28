import asyncio
from datetime import datetime, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from agent_scheduler import AgentScheduler, scheduler_enabled
from db_models import AgentProposal, AgentSettings, AgentStrategy, AgentStrategyTarget, BrokerConnection, User
from services import ibkr
from test_agent_proposals_api import LIMITS, environment, market

NOW = datetime(2026, 12, 2, 15, 0)


def _prepare(users_engine, username="alice", kill_switch=False, amount=150.0, broker=True):
    with Session(users_engine) as session:
        user_id = session.scalar(select(User.id).where(User.username == username))
        session.add(AgentSettings(user_id=user_id, kill_switch=kill_switch, **LIMITS))
        session.add(AgentStrategy(user_id=user_id, amount_per_proposal_eur=amount))
        session.add_all([
            AgentStrategyTarget(user_id=user_id, symbol="AAPL", target_pct=60.0),
            AgentStrategyTarget(user_id=user_id, symbol="MSFT", target_pct=40.0),
        ])
        if broker:
            session.add(BrokerConnection(user_id=user_id, host="127.0.0.1", port=4002, client_id=1, account_id="DU123"))
        session.commit()
        return user_id


def _add_proposal(users_engine, user_id, created_at, status="rejected"):
    with Session(users_engine) as session:
        session.add(AgentProposal(
            user_id=user_id, created_at=created_at, expires_at=created_at, trigger="manual", status=status,
            reason=None, violations=[], skipped=[],
        ))
        session.commit()


def _proposals(users_engine, user_id):
    with Session(users_engine) as session:
        return list(session.scalars(
            select(AgentProposal).where(AgentProposal.user_id == user_id).order_by(AgentProposal.id)
        ))


def _tick(users_engine, now=NOW, scheduler=None):
    scheduler = scheduler or AgentScheduler(lambda: Session(users_engine))
    asyncio.run(scheduler.tick(now))
    return scheduler


def test_due_user_gets_scheduled_proposal(users_engine, market):
    user_id = _prepare(users_engine)
    _tick(users_engine)
    [proposal] = _proposals(users_engine, user_id)
    assert (proposal.trigger, proposal.status, proposal.symbol) == ("schedule", "pending", "AAPL")
    assert proposal.expires_at - proposal.created_at == timedelta(hours=24)


@pytest.mark.parametrize("age, created", [(timedelta(days=6, hours=23), False), (timedelta(days=7), True)])
def test_runs_seven_days_after_last_proposal(users_engine, market, age, created):
    user_id = _prepare(users_engine)
    _add_proposal(users_engine, user_id, NOW - age)
    _tick(users_engine)
    assert len(_proposals(users_engine, user_id)) == (2 if created else 1)


@pytest.mark.parametrize("setup", [{"kill_switch": True}, {"amount": 0.0}, {"broker": False}])
def test_not_ready_users_are_skipped(users_engine, market, setup):
    user_id = _prepare(users_engine, **setup)
    _tick(users_engine)
    assert _proposals(users_engine, user_id) == []
    assert market.connects == 0


@pytest.mark.parametrize("now, created", [
    (datetime(2026, 12, 2, 8, 30), True),
    (datetime(2026, 12, 2, 20, 0), True),
    (datetime(2026, 12, 2, 21, 0), False),
    (datetime(2026, 12, 5, 15, 0), False),
])
def test_runs_only_while_a_market_is_open(users_engine, market, now, created):
    user_id = _prepare(users_engine)
    _tick(users_engine, now)
    assert len(_proposals(users_engine, user_id)) == (1 if created else 0)
    assert market.connects == (1 if created else 0)


def test_unreachable_gateway_retries_after_an_hour(users_engine, market, monkeypatch):
    user_id = _prepare(users_engine)
    attempts = []

    async def unreachable(connection):
        attempts.append(connection.account_id)
        raise OSError("connection refused")

    monkeypatch.setattr(ibkr, "connect_async", unreachable)
    scheduler = _tick(users_engine)
    _tick(users_engine, NOW + timedelta(minutes=30), scheduler)
    assert len(attempts) == 1
    _tick(users_engine, NOW + timedelta(hours=1), scheduler)
    assert len(attempts) == 2
    assert _proposals(users_engine, user_id) == []


def test_each_user_is_handled_separately(users_engine, market):
    alice = _prepare(users_engine)
    bob = _prepare(users_engine, username="bob", kill_switch=True)
    _tick(users_engine)
    assert len(_proposals(users_engine, alice)) == 1
    assert _proposals(users_engine, bob) == []


@pytest.mark.parametrize("raw, expected", [("true", True), ("false", False)])
def test_scheduler_enabled_flag(monkeypatch, raw, expected):
    monkeypatch.setenv("AGENT_SCHEDULER_ENABLED", raw)
    assert scheduler_enabled() is expected


@pytest.mark.parametrize("raw", [None, "", "yes", "True"])
def test_scheduler_flag_must_be_explicit(monkeypatch, raw):
    if raw is None:
        monkeypatch.delenv("AGENT_SCHEDULER_ENABLED", raising=False)
    else:
        monkeypatch.setenv("AGENT_SCHEDULER_ENABLED", raw)
    with pytest.raises(RuntimeError, match="AGENT_SCHEDULER_ENABLED"):
        scheduler_enabled()
