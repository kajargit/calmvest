import argparse
import getpass
import json
import sys
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth import MIN_PASSWORD_LENGTH, hash_password, password_problem
from db import database_url, make_engine
from db_models import BrokerConnection, MetalEntry, PortfolioEntry, User, WatchlistEntry
from services import ibkr

USER_DATA_MODELS = (WatchlistEntry, PortfolioEntry, MetalEntry)
PASSWORD_MESSAGES = {
    "password_too_short": f"Parool peab olema vähemalt {MIN_PASSWORD_LENGTH} märki.",
    "password_needs_special": "Parool peab sisaldama vähemalt üht erimärki (nt ! ? # % - _).",
}


def _prompt_password() -> str:
    password = getpass.getpass("Parool: ")
    problem = password_problem(password)
    if problem:
        sys.exit(PASSWORD_MESSAGES[problem])
    if getpass.getpass("Parool uuesti: ") != password:
        sys.exit("Paroolid ei kattu.")
    return password


def create_user(username: str) -> None:
    engine = make_engine(database_url())
    with Session(engine) as session:
        if session.scalar(select(func.count()).select_from(User)):
            sys.exit("Kasutaja on juba olemas. Calmvest toetab ühte kasutajat paigalduse kohta.")
    password = _prompt_password()
    with Session(engine) as session:
        session.add(User(username=username, password_hash=hash_password(password)))
        try:
            session.commit()
        except IntegrityError:
            sys.exit(f"Kasutaja '{username}' on juba olemas.")
    engine.dispose()
    print(f"Kasutaja '{username}' loodud.")


def _read_json_list(path: Path) -> list:
    if not path.exists():
        sys.exit(f"Faili ei leitud: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _count(session: Session, model, user_id: int) -> int:
    return session.scalar(select(func.count()).select_from(model).where(model.user_id == user_id))


def import_json(username: str, data_dir: Path) -> None:
    watchlist = _read_json_list(data_dir / "watchlist.json")
    portfolio = _read_json_list(data_dir / "portfolio.json")
    metals = _read_json_list(data_dir / "metals.json")

    engine = make_engine(database_url())
    with Session(engine) as session:
        user = session.scalar(select(User).where(User.username == username))
        if user is None:
            sys.exit(f"Kasutajat '{username}' ei ole.")
        if any(_count(session, model, user.id) for model in USER_DATA_MODELS):
            sys.exit(f"Kasutajal '{username}' on andmebaasis juba andmeid, importi ei tehta.")

        session.add_all(WatchlistEntry(user_id=user.id, ticker=ticker) for ticker in watchlist)
        session.add_all(
            PortfolioEntry(
                id=p["id"], user_id=user.id, ticker=p["ticker"],
                shares=p["shares"], avg_price=p["avg_price"], currency=p["currency"],
            )
            for p in portfolio
        )
        session.add_all(
            MetalEntry(
                id=m["id"], user_id=user.id, metal=m["metal"], amount=m["amount"],
                unit=m["unit"], avg_price=m["avg_price"], currency=m["currency"],
            )
            for m in metals
        )
        session.commit()

        for model, source in zip(USER_DATA_MODELS, (watchlist, portfolio, metals)):
            print(f"{model.__tablename__}: JSON {len(source)}, andmebaasis {_count(session, model, user.id)}")
    engine.dispose()


def _print_snapshot(snapshot: ibkr.IbAccountSnapshot) -> None:
    print(f"Konto: {snapshot.account}")
    for currency, amount in sorted(snapshot.net_liquidation.items()):
        print(f"  Netoväärtus: {amount:,.2f} {currency}")
    for currency, amount in sorted(snapshot.cash.items()):
        print(f"  Raha: {amount:,.2f} {currency}")
    if not snapshot.positions:
        print("  Positsioone ei ole.")
    for pos in snapshot.positions:
        price = f"{pos.market_price:,.2f}" if pos.market_price is not None else "hind puudub"
        print(f"  {pos.symbol} ({pos.sec_type}): {pos.quantity:g} @ {pos.avg_cost:,.2f} {pos.currency}, turuhind {price}")


def _user_by_name(session: Session, username: str) -> User:
    user = session.scalar(select(User).where(User.username == username))
    if user is None:
        sys.exit(f"Kasutajat '{username}' ei ole.")
    return user


def broker_connect(username: str, host: str, port: int, client_id: int, account_id: str) -> None:
    try:
        ibkr.require_paper_account_id(account_id)
    except RuntimeError as e:
        sys.exit(str(e))
    if not 1 <= port <= 65535:
        sys.exit(f"Vigane port: {port}")
    engine = make_engine(database_url())
    with Session(engine) as session:
        user = _user_by_name(session, username)
        connection = session.scalar(select(BrokerConnection).where(BrokerConnection.user_id == user.id))
        action = "uuendatud" if connection else "loodud"
        if connection is None:
            connection = BrokerConnection(user_id=user.id)
            session.add(connection)
        connection.host = host
        connection.port = port
        connection.client_id = client_id
        connection.account_id = account_id
        session.commit()
    engine.dispose()
    print(f"Kasutaja '{username}' brokeri ühendus {action}: {host}:{port}, konto {account_id}")


def _broker_connection(username: str) -> BrokerConnection:
    engine = make_engine(database_url())
    with Session(engine) as session:
        user = _user_by_name(session, username)
        connection = session.scalar(select(BrokerConnection).where(BrokerConnection.user_id == user.id))
        if connection is None:
            sys.exit(f"Kasutajal '{username}' ei ole brokeri ühendust (vt broker-connect).")
        session.expunge(connection)
    engine.dispose()
    return connection


def ib_check(username: str) -> None:
    connection = _broker_connection(username)
    try:
        ib = ibkr.connect(connection)
    except OSError as e:
        sys.exit(f"IB Gateway ei vasta ({connection.host}:{connection.port}): {e}")
    try:
        _print_snapshot(ibkr.account_snapshot(ib, connection.account_id))
    finally:
        ib.disconnect()


def main() -> None:
    parser = argparse.ArgumentParser(prog="manage.py")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create-user", help="Loo uus kasutaja")
    create.add_argument("username")
    importer = commands.add_parser("import-json", help="Impordi JSON-failid kasutaja alla")
    importer.add_argument("username")
    importer.add_argument("data_dir", type=Path)
    broker = commands.add_parser("broker-connect", help="Seo kasutajaga IB Gateway ühendus")
    broker.add_argument("username")
    broker.add_argument("--host", required=True)
    broker.add_argument("--port", type=int, required=True)
    broker.add_argument("--client-id", type=int, required=True)
    broker.add_argument("--account", required=True)
    checker = commands.add_parser("ib-check", help="Kontrolli kasutaja IB Gateway ühendust (ainult lugemine)")
    checker.add_argument("username")
    args = parser.parse_args()
    if args.command == "create-user":
        create_user(args.username)
    elif args.command == "import-json":
        import_json(args.username, args.data_dir)
    elif args.command == "broker-connect":
        broker_connect(args.username, args.host, args.port, args.client_id, args.account)
    elif args.command == "ib-check":
        ib_check(args.username)


if __name__ == "__main__":
    main()
