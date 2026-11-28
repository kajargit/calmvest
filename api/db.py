import os
from collections.abc import Iterator
from functools import cache

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session


def database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return url


def make_engine(url: str) -> Engine:
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _enable_foreign_keys(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return engine


@cache
def get_engine() -> Engine:
    return make_engine(database_url())


def get_db() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
