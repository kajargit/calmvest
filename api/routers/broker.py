import logging
from dataclasses import asdict

from fastapi import APIRouter, Depends
from ib_async import IB
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db
from db_models import BrokerConnection, User
from models import BrokerAccount, BrokerConnectionUpdate, BrokerConnectionValues, BrokerMode
from routers.agent import require_password
from routers.auth import current_user
from routers.settings import write_settings_audit
from services import ibkr
from services.messages import http_error

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/broker", tags=["broker"])


def user_connection(user: User = Depends(current_user), db: Session = Depends(get_db)) -> BrokerConnection:
    connection = db.scalar(select(BrokerConnection).where(BrokerConnection.user_id == user.id))
    if connection is None:
        raise http_error(404, "broker_not_connected")
    return connection


async def open_gateway(connection: BrokerConnection, trading: bool = False) -> IB:
    connect = ibkr.connect_trading_async if trading else ibkr.connect_async
    try:
        return await connect(connection)
    except ibkr.AccountMismatchError:
        raise http_error(409, "gateway_wrong_account")
    except ibkr.AccountModeMismatchError:
        raise http_error(409, "account_mode_mismatch", mode=ibkr.trading_mode())
    except OSError as e:
        logger.warning("IB Gateway %s:%s unreachable: %s", connection.host, connection.port, e)
        raise http_error(503, "gateway_unreachable")


@router.get("/mode", response_model=BrokerMode)
def get_mode(user: User = Depends(current_user)):
    return BrokerMode(mode=ibkr.trading_mode())


@router.get("/connection", response_model=BrokerConnectionValues)
def get_connection(connection: BrokerConnection = Depends(user_connection)):
    return BrokerConnectionValues(**{name: getattr(connection, name) for name in BrokerConnectionValues.model_fields})


@router.put("/connection", response_model=BrokerConnectionValues)
def update_connection(body: BrokerConnectionUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_password(user, body.password, "password_required_broker")
    try:
        ibkr.require_account_for_mode(body.account_id)
    except ibkr.AccountModeMismatchError:
        raise http_error(422, "account_mode_mismatch", mode=ibkr.trading_mode())
    values = body.model_dump(exclude={"password"})
    connection = db.scalar(select(BrokerConnection).where(BrokerConnection.user_id == user.id))
    previous = None if connection is None else {name: getattr(connection, name) for name in values}
    if connection is None:
        connection = BrokerConnection(user_id=user.id)
        db.add(connection)
    for name, value in values.items():
        setattr(connection, name, value)
    if previous != values:
        write_settings_audit(db, user, "broker_connection_changed", {"old": previous, "new": values})
    db.commit()
    return BrokerConnectionValues(**values)


@router.get("/account", response_model=BrokerAccount)
async def get_account(connection: BrokerConnection = Depends(user_connection)):
    ib = await open_gateway(connection)
    try:
        snapshot = ibkr.account_snapshot(ib, connection.account_id)
    finally:
        ib.disconnect()
    return BrokerAccount(mode=ibkr.trading_mode(), **asdict(snapshot))
