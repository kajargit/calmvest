import asyncio
import logging
import os
from collections.abc import Callable
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import get_engine
from db_models import AgentProposal, AgentSettings, AgentStrategy, AgentStrategyTarget, BrokerConnection, User
from routers.agent_proposals import TRIGGER_SCHEDULE, create_proposal, expire_stale, pending_proposal, utcnow
from services import markets

logger = logging.getLogger(__name__)

SCHEDULE_INTERVAL = timedelta(days=7)
RETRY_AFTER = timedelta(hours=1)
TICK_SECONDS = 60
ENABLED_VALUES = {"true": True, "false": False}


def scheduler_enabled() -> bool:
    raw = os.environ.get("AGENT_SCHEDULER_ENABLED")
    if raw not in ENABLED_VALUES:
        raise RuntimeError(f"AGENT_SCHEDULER_ENABLED must be 'true' or 'false', got {raw!r}")
    return ENABLED_VALUES[raw]


def _strategy_ready(db: Session, user: User) -> bool:
    settings = db.scalar(select(AgentSettings).where(AgentSettings.user_id == user.id))
    if settings is None or settings.kill_switch:
        return False
    strategy = db.scalar(select(AgentStrategy).where(AgentStrategy.user_id == user.id))
    if strategy is None or strategy.amount_per_proposal_eur <= 0:
        return False
    return db.scalar(select(AgentStrategyTarget.id).where(AgentStrategyTarget.user_id == user.id).limit(1)) is not None


def due_users(db: Session, now: datetime) -> list[tuple[User, BrokerConnection]]:
    due = []
    rows = db.execute(select(User, BrokerConnection).join(BrokerConnection, BrokerConnection.user_id == User.id))
    for user, connection in rows:
        if not _strategy_ready(db, user):
            continue
        latest = db.scalar(select(func.max(AgentProposal.created_at)).where(AgentProposal.user_id == user.id))
        if latest is not None and now - latest < SCHEDULE_INTERVAL:
            continue
        due.append((user, connection))
    return due


class AgentScheduler:
    def __init__(self, session_factory: Callable[[], Session] | None = None):
        self._session_factory = session_factory or (lambda: Session(get_engine()))
        self._retry_at: dict[int, datetime] = {}

    async def tick(self, now: datetime) -> None:
        with self._session_factory() as db:
            due = [(u, c) for u, c in due_users(db, now) if self._retry_at.get(u.id, datetime.min) <= now]
            if not due or not any(markets.in_trading_window(m, now) for m in markets.MARKETS):
                return
            for user, connection in due:
                expire_stale(db, user, now)
                if pending_proposal(db, user) is not None:
                    db.commit()
                    continue
                try:
                    proposal = await create_proposal(db, user, connection, TRIGGER_SCHEDULE, now)
                except (HTTPException, OSError, RuntimeError) as e:
                    db.rollback()
                    detail = e.detail if isinstance(e, HTTPException) else str(e)
                    logger.warning("Agent scheduler: proposal for user %s failed: %s", user.id, detail)
                    self._retry_at[user.id] = now + RETRY_AFTER
                    continue
                self._retry_at.pop(user.id, None)
                logger.info("Agent scheduler: proposal %s for user %s (%s)", proposal.id, user.id, proposal.status)

    async def run_forever(self) -> None:
        while True:
            try:
                await self.tick(utcnow())
            except Exception:
                logger.exception("Agent scheduler tick failed")
            await asyncio.sleep(TICK_SECONDS)
