from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import make_engine
from db_models import AgentSettings, Base, User, UserApiKey, WatchlistEntry

API_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def migrated_engine(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    command.upgrade(Config(str(API_DIR / "alembic.ini")), "head")
    engine = make_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def session():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s
    engine.dispose()


def _add_user(session: Session, username: str) -> User:
    user = User(username=username, password_hash="x")
    session.add(user)
    session.commit()
    return user


def test_migration_creates_all_model_tables(migrated_engine):
    tables = set(inspect(migrated_engine).get_table_names()) - {"alembic_version"}
    assert tables == set(Base.metadata.tables)


def test_migration_matches_models(migrated_engine):
    with migrated_engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []


def test_same_ticker_twice_for_same_user_is_rejected(session):
    user = _add_user(session, "a")
    session.add_all([
        WatchlistEntry(user_id=user.id, ticker="AAPL"),
        WatchlistEntry(user_id=user.id, ticker="AAPL"),
    ])
    with pytest.raises(IntegrityError):
        session.commit()


def test_same_ticker_for_different_users_is_allowed(session):
    a = _add_user(session, "a")
    b = _add_user(session, "b")
    session.add_all([
        WatchlistEntry(user_id=a.id, ticker="AAPL"),
        WatchlistEntry(user_id=b.id, ticker="AAPL"),
    ])
    session.commit()
    assert session.scalar(select(func.count()).select_from(WatchlistEntry)) == 2


def test_duplicate_username_is_rejected(session):
    _add_user(session, "a")
    session.add(User(username="a", password_hash="y"))
    with pytest.raises(IntegrityError):
        session.commit()


def test_deleting_user_removes_their_data(session):
    user = _add_user(session, "a")
    session.add(WatchlistEntry(user_id=user.id, ticker="AAPL"))
    session.commit()
    session.delete(user)
    session.commit()
    assert session.scalar(select(func.count()).select_from(WatchlistEntry)) == 0


def test_watchlist_entry_for_unknown_user_is_rejected(session):
    session.add(WatchlistEntry(user_id=999, ticker="AAPL"))
    with pytest.raises(IntegrityError):
        session.commit()


def test_same_api_key_provider_twice_for_same_user_is_rejected(session):
    user = _add_user(session, "a")
    session.add_all([
        UserApiKey(user_id=user.id, provider="finnhub", api_key="one"),
        UserApiKey(user_id=user.id, provider="finnhub", api_key="two"),
    ])
    with pytest.raises(IntegrityError):
        session.commit()


def test_api_keys_for_different_providers_and_users_are_allowed(session):
    a = _add_user(session, "a")
    b = _add_user(session, "b")
    session.add_all([
        UserApiKey(user_id=a.id, provider="finnhub", api_key="a-finnhub"),
        UserApiKey(user_id=a.id, provider="anthropic", api_key="a-anthropic"),
        UserApiKey(user_id=b.id, provider="finnhub", api_key="b-finnhub"),
    ])
    session.commit()
    assert session.scalar(select(func.count()).select_from(UserApiKey)) == 3


def test_automatic_proposals_are_off_by_default(migrated_engine):
    with Session(migrated_engine) as s:
        user = User(username="a", password_hash="x")
        s.add(user)
        s.flush()
        s.execute(AgentSettings.__table__.insert().values(
            user_id=user.id, budget_total_eur=0, monthly_max_eur=0, trade_max_eur=0,
            max_position_pct=0, max_trades_per_day=0, max_price_deviation_pct=0,
        ))
        s.commit()
        assert s.scalar(select(AgentSettings.auto_proposals)) is False
