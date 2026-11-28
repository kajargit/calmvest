import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import make_engine
from db_models import AgentAuditEntry, AgentSettings, Base, User
from services import agent_limits

CAPS_ENV = {"AGENT_MAX_TOTAL_EUR": "10000", "AGENT_MAX_MONTHLY_EUR": "1000", "AGENT_MAX_TRADE_EUR": "500"}


@pytest.fixture
def caps_env(monkeypatch):
    for name, value in CAPS_ENV.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def session():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        s.add(User(username="alice", password_hash="x"))
        s.commit()
        yield s
    engine.dispose()


def test_limit_caps_reads_environment(caps_env):
    assert agent_limits.limit_caps() == agent_limits.LimitCaps(total_eur=10000.0, monthly_eur=1000.0, trade_eur=500.0)


@pytest.mark.parametrize("name", CAPS_ENV)
def test_limit_caps_fails_when_missing(caps_env, monkeypatch, name):
    monkeypatch.delenv(name)
    with pytest.raises(RuntimeError, match=name):
        agent_limits.limit_caps()


@pytest.mark.parametrize("value", ["abc", "0", "-5", "nan", "inf"])
def test_limit_caps_rejects_invalid_values(caps_env, monkeypatch, value):
    monkeypatch.setenv("AGENT_MAX_TRADE_EUR", value)
    with pytest.raises(RuntimeError, match="AGENT_MAX_TRADE_EUR"):
        agent_limits.limit_caps()


@pytest.mark.parametrize("name, value", [("AGENT_MAX_TRADE_EUR", "2000"), ("AGENT_MAX_MONTHLY_EUR", "20000")])
def test_limit_caps_rejects_inconsistent_order(caps_env, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(RuntimeError, match="must satisfy"):
        agent_limits.limit_caps()


def test_new_settings_start_disabled(session):
    user = session.query(User).one()
    session.add(AgentSettings(user_id=user.id))
    session.commit()
    settings = session.query(AgentSettings).one()
    assert settings.kill_switch is True
    assert (settings.budget_total_eur, settings.monthly_max_eur, settings.trade_max_eur) == (0.0, 0.0, 0.0)
    assert settings.max_trades_per_day == 0


def test_one_settings_row_per_user(session):
    user = session.query(User).one()
    session.add_all([AgentSettings(user_id=user.id), AgentSettings(user_id=user.id)])
    with pytest.raises(IntegrityError):
        session.commit()


def test_audit_entry_stores_details(session):
    user = session.query(User).one()
    session.add(AgentAuditEntry(user_id=user.id, event="settings_changed", details={"trade_max_eur": [0, 500]}))
    session.commit()
    entry = session.query(AgentAuditEntry).one()
    assert entry.details == {"trade_max_eur": [0, 500]}
    assert entry.created_at is not None
