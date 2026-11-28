from typing import get_args

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db
from db_models import SettingsAuditEntry, User, UserApiKey
from models import AgentAutomationSettings, ApiKeyProvider, ApiKeyStatus, ApiKeyUpdate, SettingsAuditView
from routers.agent import load_settings, require_password
from routers.auth import current_user
from services import api_keys
from services.messages import http_error

router = APIRouter(prefix="/settings", tags=["settings"])

PROVIDERS: tuple[str, ...] = get_args(ApiKeyProvider)
AUDIT_MAX_ENTRIES = 200


def write_settings_audit(db: Session, user: User, event: str, details: dict) -> None:
    db.add(SettingsAuditEntry(user_id=user.id, event=event, details=details))


def load_clients(db: Session, user: User) -> api_keys.ProviderClients:
    rows = db.scalars(select(UserApiKey).where(UserApiKey.user_id == user.id))
    return api_keys.ProviderClients({row.provider: row.api_key for row in rows})


def provider_clients(user: User = Depends(current_user), db: Session = Depends(get_db)) -> api_keys.ProviderClients:
    return load_clients(db, user)


def _stored_key(db: Session, user: User, provider: str) -> UserApiKey | None:
    return db.scalar(select(UserApiKey).where(UserApiKey.user_id == user.id, UserApiKey.provider == provider))


def _status(provider: str, entry: UserApiKey | None) -> ApiKeyStatus:
    if entry is None:
        return ApiKeyStatus(provider=provider, configured=False, last4=None, updated_at=None)
    return ApiKeyStatus(provider=provider, configured=True, last4=entry.api_key[-4:], updated_at=entry.updated_at)


@router.get("/api-keys", response_model=list[ApiKeyStatus])
def get_api_keys(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [_status(provider, _stored_key(db, user, provider)) for provider in PROVIDERS]


@router.put("/api-keys/{provider}", response_model=ApiKeyStatus)
def update_api_key(
    provider: ApiKeyProvider, body: ApiKeyUpdate, user: User = Depends(current_user), db: Session = Depends(get_db),
):
    require_password(user, body.password, "password_required_api_key")
    entry = _stored_key(db, user, provider)
    if entry is not None and entry.api_key == body.api_key:
        return _status(provider, entry)
    old_last4 = entry.api_key[-4:] if entry else None
    if entry is None:
        entry = UserApiKey(user_id=user.id, provider=provider, api_key=body.api_key)
        db.add(entry)
    else:
        entry.api_key = body.api_key
    write_settings_audit(db, user, "api_key_changed", {
        "provider": provider, "old_last4": old_last4, "new_last4": body.api_key[-4:],
    })
    db.commit()
    db.refresh(entry)
    return _status(provider, entry)


@router.post("/api-keys/{provider}/check", status_code=204)
def check_api_key(provider: ApiKeyProvider, user: User = Depends(current_user), db: Session = Depends(get_db)):
    entry = _stored_key(db, user, provider)
    if entry is None:
        raise http_error(404, "api_key_missing", provider=provider)
    try:
        api_keys.check_key(provider, entry.api_key)
    except api_keys.ApiKeyRejected:
        raise http_error(422, "api_key_invalid", provider=provider)
    except api_keys.ProviderUnreachable:
        raise http_error(503, "provider_unreachable", provider=provider)
    return Response(status_code=204)


@router.get("/agent", response_model=AgentAutomationSettings)
def get_agent_automation(user: User = Depends(current_user), db: Session = Depends(get_db)):
    settings = load_settings(db, user)
    db.commit()
    return AgentAutomationSettings(auto_proposals=settings.auto_proposals)


@router.put("/agent", response_model=AgentAutomationSettings)
def update_agent_automation(
    body: AgentAutomationSettings, user: User = Depends(current_user), db: Session = Depends(get_db),
):
    settings = load_settings(db, user)
    if settings.auto_proposals != body.auto_proposals:
        write_settings_audit(db, user, "auto_proposals_changed", {"old": settings.auto_proposals, "new": body.auto_proposals})
        settings.auto_proposals = body.auto_proposals
    db.commit()
    return AgentAutomationSettings(auto_proposals=settings.auto_proposals)


@router.get("/audit", response_model=list[SettingsAuditView])
def get_settings_audit(
    limit: int = Query(default=50, ge=1, le=AUDIT_MAX_ENTRIES),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    entries = db.scalars(
        select(SettingsAuditEntry)
        .where(SettingsAuditEntry.user_id == user.id)
        .order_by(SettingsAuditEntry.created_at.desc(), SettingsAuditEntry.id.desc())
        .limit(limit)
    )
    return [SettingsAuditView(id=e.id, created_at=e.created_at, event=e.event, details=e.details) for e in entries]
