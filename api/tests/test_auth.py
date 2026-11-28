import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

import manage
from auth import hash_password, verify_password
from db import make_engine
from db_models import Base, User

VALID_PASSWORD = "salajane!1"


@pytest.fixture
def engine(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    engine = make_engine(url)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


def _answer_prompts(monkeypatch, *answers: str) -> None:
    replies = iter(answers)
    monkeypatch.setattr(manage.getpass, "getpass", lambda _prompt: next(replies))


def _user_count(engine) -> int:
    with Session(engine) as session:
        return session.scalar(select(func.count()).select_from(User))


def test_correct_password_verifies():
    assert verify_password(hash_password(VALID_PASSWORD), VALID_PASSWORD)


def test_wrong_password_does_not_verify():
    assert not verify_password(hash_password(VALID_PASSWORD), "vale!parool")


def test_create_user_stores_verifiable_hash(engine, monkeypatch):
    _answer_prompts(monkeypatch, VALID_PASSWORD, VALID_PASSWORD)
    manage.create_user("alice")
    with Session(engine) as session:
        user = session.scalars(select(User)).one()
    assert user.username == "alice"
    assert user.password_hash != VALID_PASSWORD
    assert verify_password(user.password_hash, VALID_PASSWORD)


@pytest.mark.parametrize("password", ["lühi!1", "pikkparool1", "pikk parool 1"])
def test_weak_password_is_rejected(engine, monkeypatch, password):
    _answer_prompts(monkeypatch, password, password)
    with pytest.raises(SystemExit):
        manage.create_user("alice")
    assert _user_count(engine) == 0


def test_mismatched_passwords_are_rejected(engine, monkeypatch):
    _answer_prompts(monkeypatch, VALID_PASSWORD, "teine!parool")
    with pytest.raises(SystemExit):
        manage.create_user("alice")
    assert _user_count(engine) == 0


@pytest.mark.parametrize("second", ["alice", "bob"])
def test_only_one_user_can_be_created(engine, monkeypatch, second):
    _answer_prompts(monkeypatch, VALID_PASSWORD, VALID_PASSWORD, VALID_PASSWORD, VALID_PASSWORD)
    manage.create_user("alice")
    with pytest.raises(SystemExit, match="ühte kasutajat"):
        manage.create_user(second)
    assert _user_count(engine) == 1


def test_missing_database_url_fails_loudly(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    _answer_prompts(monkeypatch, VALID_PASSWORD, VALID_PASSWORD)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        manage.create_user("alice")
