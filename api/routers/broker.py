import logging
from dataclasses import asdict

from fastapi import APIRouter, Depends
from ib_async import IB
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db
from db_models import BrokerConnection, User
from models import BrokerAccount
from routers.auth import current_user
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
    except OSError as e:
        logger.warning("IB Gateway %s:%s unreachable: %s", connection.host, connection.port, e)
        raise http_error(503, "gateway_unreachable")


@router.get("/account", response_model=BrokerAccount)
async def get_account(connection: BrokerConnection = Depends(user_connection)):
    ib = await open_gateway(connection)
    try:
        snapshot = ibkr.account_snapshot(ib, connection.account_id)
    finally:
        ib.disconnect()
    return BrokerAccount(mode=ibkr.trading_mode(), **asdict(snapshot))
