from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import verify_password
from db import get_db
from db_models import AgentAuditEntry, AgentSettings, AgentStrategy, AgentStrategyTarget, User
from models import (
    AgentAuditView, AgentCaps, AgentLimitValues, AgentSettingsUpdate, AgentSettingsView, AgentStrategyValues,
    KillSwitchRequest, StrategyTarget,
)
from routers.auth import current_user
from services.agent_limits import LimitCaps, limit_caps
from services.agent_strategy import StrategyError, normalize_targets, validate_amount
from services.risk import effective_limits
from services.messages import http_error, http_error_from

router = APIRouter(prefix="/agent", tags=["agent"])

LIMIT_FIELDS = tuple(AgentLimitValues.model_fields)
CAPPED_FIELDS = {"budget_total_eur": "total_eur", "monthly_max_eur": "monthly_eur", "trade_max_eur": "trade_eur"}
AUDIT_MAX_ENTRIES = 200


def load_settings(db: Session, user: User) -> AgentSettings:
    settings = db.scalar(select(AgentSettings).where(AgentSettings.user_id == user.id))
    if settings is None:
        settings = AgentSettings(user_id=user.id)
        db.add(settings)
        db.flush()
    return settings


def _view(settings: AgentSettings, caps: LimitCaps) -> AgentSettingsView:
    return AgentSettingsView(
        **{name: getattr(settings, name) for name in LIMIT_FIELDS},
        kill_switch=settings.kill_switch,
        caps=AgentCaps(total_eur=caps.total_eur, monthly_eur=caps.monthly_eur, trade_eur=caps.trade_eur),
    )


def write_audit(db: Session, user: User, event: str, details: dict) -> None:
    db.add(AgentAuditEntry(user_id=user.id, event=event, details=details))


def require_password(user: User, password: str | None, code: str) -> None:
    if not password:
        raise http_error(403, code)
    if not verify_password(user.password_hash, password):
        raise http_error(403, "wrong_password")


@router.get("/settings", response_model=AgentSettingsView)
def get_settings(user: User = Depends(current_user), db: Session = Depends(get_db)):
    caps = limit_caps()
    settings = load_settings(db, user)
    db.commit()
    return _view(settings, caps)


@router.put("/settings", response_model=AgentSettingsView)
def update_settings(body: AgentSettingsUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    caps = limit_caps()
    for name, cap_name in CAPPED_FIELDS.items():
        cap = getattr(caps, cap_name)
        if getattr(body, name) > cap:
            raise http_error(422, "limit_above_cap", field=name, cap_eur=cap)

    settings = load_settings(db, user)
    changes = {
        name: [getattr(settings, name), getattr(body, name)]
        for name in LIMIT_FIELDS
        if getattr(body, name) != getattr(settings, name)
    }
    if any(new > old for old, new in changes.values()):
        require_password(user, body.password, "password_required_raise")

    if changes:
        for name, (_, new) in changes.items():
            setattr(settings, name, new)
        write_audit(db, user, "settings_changed", changes)
    db.commit()
    return _view(settings, caps)


@router.post("/kill-switch", response_model=AgentSettingsView)
def set_kill_switch(body: KillSwitchRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    caps = limit_caps()
    settings = load_settings(db, user)
    if not body.active:
        require_password(user, body.password, "password_required_release")
    if settings.kill_switch != body.active:
        settings.kill_switch = body.active
        write_audit(db, user, "kill_switch_on" if body.active else "kill_switch_off", {})
    db.commit()
    return _view(settings, caps)


def load_strategy(db: Session, user: User) -> AgentStrategy:
    strategy = db.scalar(select(AgentStrategy).where(AgentStrategy.user_id == user.id))
    if strategy is None:
        strategy = AgentStrategy(user_id=user.id)
        db.add(strategy)
        db.flush()
    return strategy


def load_targets(db: Session, user: User) -> list[AgentStrategyTarget]:
    return list(db.scalars(
        select(AgentStrategyTarget).where(AgentStrategyTarget.user_id == user.id).order_by(AgentStrategyTarget.id)
    ))


def _strategy_view(db: Session, user: User, strategy: AgentStrategy) -> AgentStrategyValues:
    return AgentStrategyValues(
        amount_per_proposal_eur=strategy.amount_per_proposal_eur,
        targets=[StrategyTarget(symbol=t.symbol, target_pct=t.target_pct) for t in load_targets(db, user)],
    )


@router.get("/strategy", response_model=AgentStrategyValues)
def get_strategy(user: User = Depends(current_user), db: Session = Depends(get_db)):
    strategy = load_strategy(db, user)
    db.commit()
    return _strategy_view(db, user, strategy)


@router.put("/strategy", response_model=AgentStrategyValues)
def update_strategy(body: AgentStrategyValues, user: User = Depends(current_user), db: Session = Depends(get_db)):
    caps = limit_caps()
    settings = load_settings(db, user)
    try:
        targets = normalize_targets([(t.symbol, t.target_pct) for t in body.targets])
        validate_amount(body.amount_per_proposal_eur, effective_limits(settings, caps).trade_max_eur)
    except StrategyError as e:
        raise http_error_from(422, e) from None

    strategy = load_strategy(db, user)
    changes: dict = {}
    if body.amount_per_proposal_eur != strategy.amount_per_proposal_eur:
        changes["amount_per_proposal_eur"] = [strategy.amount_per_proposal_eur, body.amount_per_proposal_eur]
        strategy.amount_per_proposal_eur = body.amount_per_proposal_eur
    changes.update(replace_targets(db, user, targets))
    if changes:
        write_audit(db, user, "strategy_changed", changes)
    db.commit()
    return _strategy_view(db, user, strategy)


def replace_targets(db: Session, user: User, targets: dict[str, float]) -> dict:
    existing = {t.symbol: t for t in load_targets(db, user)}
    old_targets = {symbol: row.target_pct for symbol, row in existing.items()}
    if targets == old_targets:
        return {}
    for symbol, row in existing.items():
        if symbol in targets:
            row.target_pct = targets[symbol]
        else:
            db.delete(row)
    db.add_all(
        AgentStrategyTarget(user_id=user.id, symbol=symbol, target_pct=pct)
        for symbol, pct in targets.items()
        if symbol not in existing
    )
    return {"targets": [old_targets, targets]}


def strategy_view(db: Session, user: User) -> AgentStrategyValues:
    return _strategy_view(db, user, load_strategy(db, user))


@router.get("/audit", response_model=list[AgentAuditView])
def get_audit(
    limit: int = Query(default=50, ge=1, le=AUDIT_MAX_ENTRIES),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    entries = db.scalars(
        select(AgentAuditEntry)
        .where(AgentAuditEntry.user_id == user.id)
        .order_by(AgentAuditEntry.created_at.desc(), AgentAuditEntry.id.desc())
        .limit(limit)
    )
    return [AgentAuditView(id=e.id, created_at=e.created_at, event=e.event, details=e.details) for e in entries]
