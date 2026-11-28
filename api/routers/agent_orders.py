from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db
from db_models import AgentOrder, BrokerConnection, User
from models import AgentOrderView
from routers.agent_proposals import apply_order_state, order_view, utcnow
from routers.auth import current_user
from routers.broker import open_gateway, user_connection
from services import ibkr

router = APIRouter(prefix="/agent/orders", tags=["agent"])

ORDERS_MAX = 100


def _orders(db: Session, user: User, limit: int) -> list[AgentOrder]:
    return list(db.scalars(
        select(AgentOrder)
        .where(AgentOrder.user_id == user.id)
        .order_by(AgentOrder.created_at.desc(), AgentOrder.id.desc())
        .limit(limit)
    ))


@router.get("", response_model=list[AgentOrderView])
def list_orders(
    limit: int = Query(default=50, ge=1, le=ORDERS_MAX),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return [order_view(o) for o in _orders(db, user, limit)]


@router.post("/refresh", response_model=list[AgentOrderView])
async def refresh_orders(
    connection: BrokerConnection = Depends(user_connection),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    ib = await open_gateway(connection)
    try:
        states = await ibkr.order_states(ib)
    finally:
        ib.disconnect()
    now = utcnow()
    orders = _orders(db, user, ORDERS_MAX)
    for order in orders:
        state = states.get(f"{ibkr.ORDER_REF_PREFIX}{order.id}")
        if state is not None:
            apply_order_state(order, state, now)
    db.commit()
    return [order_view(o) for o in orders]
