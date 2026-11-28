import json

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

import manage
from db import make_engine
from db_models import Base, MetalEntry, PortfolioEntry, User, WatchlistEntry

WATCHLIST = ["NVDA", "AAPL", "TSM1T.TL"]
PORTFOLIO = [
    {"id": "11111111-1111-1111-1111-111111111111", "ticker": "AAPL", "shares": 10.0, "avg_price": 150.5, "currency": "USD"},
    {"id": "22222222-2222-2222-2222-222222222222", "ticker": "TSM1T.TL", "shares": 500.0, "avg_price": 1.97, "currency": "EUR"},
]
METALS = [
    {"id": "33333333-3333-3333-3333-333333333333", "metal": "gold", "amount": 3.0, "unit": "oz", "avg_price": 2800.0, "currency": "EUR"},
]


@pytest.fixture
def engine(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    engine = make_engine(url)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([User(username="alice", password_hash="x"), User(username="bob", password_hash="x")])
        session.commit()
    yield engine
    engine.dispose()


@pytest.fixture
def data_dir(tmp_path):
    directory = tmp_path / "data"
    directory.mkdir()
    for name, content in (("watchlist.json", WATCHLIST), ("portfolio.json", PORTFOLIO), ("metals.json", METALS)):
        (directory / name).write_text(json.dumps(content), encoding="utf-8")
    return directory


def _user_id(session: Session, username: str) -> int:
    return session.scalar(select(User.id).where(User.username == username))


def _total_rows(engine) -> int:
    with Session(engine) as session:
        return sum(
            session.scalar(select(func.count()).select_from(model))
            for model in (WatchlistEntry, PortfolioEntry, MetalEntry)
        )


def test_import_copies_all_files_to_user(engine, data_dir):
    manage.import_json("alice", data_dir)
    with Session(engine) as session:
        user_id = _user_id(session, "alice")
        tickers = session.scalars(
            select(WatchlistEntry.ticker).where(WatchlistEntry.user_id == user_id).order_by(WatchlistEntry.id)
        ).all()
        portfolio = session.scalars(select(PortfolioEntry).where(PortfolioEntry.user_id == user_id)).all()
        metals = session.scalars(select(MetalEntry).where(MetalEntry.user_id == user_id)).all()

    assert tickers == WATCHLIST
    assert {p.id for p in portfolio} == {p["id"] for p in PORTFOLIO}
    assert {(p.ticker, p.shares, p.avg_price, p.currency) for p in portfolio} == {
        (p["ticker"], p["shares"], p["avg_price"], p["currency"]) for p in PORTFOLIO
    }
    assert [(m.id, m.metal, m.amount, m.unit, m.avg_price, m.currency) for m in metals] == [
        (m["id"], m["metal"], m["amount"], m["unit"], m["avg_price"], m["currency"]) for m in METALS
    ]


def test_other_users_data_does_not_block_import(engine, data_dir):
    with Session(engine) as session:
        session.add(WatchlistEntry(user_id=_user_id(session, "bob"), ticker="AAPL"))
        session.commit()
    manage.import_json("alice", data_dir)
    assert _total_rows(engine) == 1 + len(WATCHLIST) + len(PORTFOLIO) + len(METALS)


def test_second_import_is_rejected(engine, data_dir):
    manage.import_json("alice", data_dir)
    rows_after_first = _total_rows(engine)
    with pytest.raises(SystemExit):
        manage.import_json("alice", data_dir)
    assert _total_rows(engine) == rows_after_first


def test_unknown_user_is_rejected(engine, data_dir):
    with pytest.raises(SystemExit):
        manage.import_json("olematu", data_dir)
    assert _total_rows(engine) == 0


def test_missing_file_is_rejected_without_writing(engine, data_dir):
    (data_dir / "metals.json").unlink()
    with pytest.raises(SystemExit):
        manage.import_json("alice", data_dir)
    assert _total_rows(engine) == 0
