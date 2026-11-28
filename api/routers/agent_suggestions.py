import asyncio
import logging
from dataclasses import asdict

import anthropic
from fastapi import APIRouter, Depends
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from db import get_db
from db_models import AgentAllocationSuggestion, BrokerConnection, User
from models import AgentStrategyValues, AgentSuggestionView, AllocationRequest
from routers.agent import replace_targets, strategy_view, write_audit
from routers.agent_proposals import utcnow
from routers.auth import current_user
from routers.broker import open_gateway, user_connection
from routers.settings import provider_clients
from services import allocation_ai, ibkr, markets
from services.allocation_ai import AllocationAIError, AllocationAnswers, Candidate
from services.api_keys import ProviderClients
from services.messages import http_error, http_error_from, message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/agent/strategy/suggestions", tags=["agent"])

PENDING = "pending"
APPLIED = "applied"
DISCARDED = "discarded"


def _dropped_view(entry: dict) -> dict:
    reason = entry["reason"]
    if isinstance(reason, str):
        reason = message("legacy", text=reason).as_dict()
    return {"symbol": entry["symbol"], "reason": reason}


def _view(s: AgentAllocationSuggestion) -> AgentSuggestionView:
    return AgentSuggestionView(
        id=s.id, created_at=s.created_at, status=s.status, model=s.model, answers=s.answers,
        candidates=s.candidates, dropped=[_dropped_view(d) for d in s.dropped], research=s.research, web_notes=s.web_notes,
        targets=s.targets, summary=s.summary, risks=s.risks,
    )


def _rejection(contract: ibkr.IbContract | None) -> dict | None:
    if contract is None:
        return message("unknown_ticker_short").as_dict()
    if markets.kid_blocked(contract.currency, contract.stock_type):
        return message("kid_short").as_dict()
    return None


async def _verified_candidates(connection: BrokerConnection, candidates: list[Candidate]) -> tuple[list[Candidate], list[dict]]:
    ib = await open_gateway(connection)
    try:
        contracts = [await ibkr.contract_details(ib, c.symbol) for c in candidates]
    finally:
        ib.disconnect()
    verified: list[Candidate] = []
    rejected: list[dict] = []
    for candidate, contract in zip(candidates, contracts):
        reason = _rejection(contract)
        if reason:
            rejected.append({"symbol": candidate.symbol, "reason": reason})
        else:
            verified.append(candidate)
    return verified, rejected


async def _build(answers: AllocationAnswers, connection: BrokerConnection, clients: ProviderClients) -> dict:
    claude = clients.anthropic_client
    raw = await asyncio.to_thread(allocation_ai.ask_candidates, claude, answers)
    candidates, dropped = allocation_ai.normalize_candidates(raw)
    verified, unknown = await _verified_candidates(connection, candidates)
    dropped += unknown
    if not verified:
        raise AllocationAIError("no_valid_candidates")
    research = list(await asyncio.gather(*(asyncio.to_thread(allocation_ai.research, c.symbol, clients) for c in verified)))
    notes = await asyncio.to_thread(allocation_ai.deep_research, claude, answers, verified) if answers.deep_research else None
    final = await asyncio.to_thread(allocation_ai.ask_allocation, claude, answers, verified, research, notes)
    targets = allocation_ai.validate_allocation(final, {c.symbol for c in verified})
    reasons = {t.symbol.strip().upper(): t.reason for t in final.targets}
    return dict(
        candidates=[c.model_dump() for c in verified],
        dropped=dropped,
        research=research,
        web_notes=notes,
        targets=[{"symbol": s, "target_pct": pct, "reason": reasons[s]} for s, pct in targets.items()],
        summary=final.summary,
        risks=final.risks,
    )


@router.post("", response_model=AgentSuggestionView, status_code=201)
async def create_suggestion(
    body: AllocationRequest,
    connection: BrokerConnection = Depends(user_connection),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clients: ProviderClients = Depends(provider_clients),
):
    answers = AllocationAnswers(**body.model_dump(), language=user.language)
    try:
        fields = await _build(answers, connection, clients)
    except AllocationAIError as e:
        raise http_error_from(502, e) from None
    except anthropic.APIError as e:
        logger.warning("Claude API error during allocation suggestion: %s", e)
        raise http_error(502, "claude_unavailable") from None

    now = utcnow()
    db.execute(
        update(AgentAllocationSuggestion)
        .where(AgentAllocationSuggestion.user_id == user.id, AgentAllocationSuggestion.status == PENDING)
        .values(status=DISCARDED, decided_at=now)
    )
    suggestion = AgentAllocationSuggestion(
        user_id=user.id, created_at=now, status=PENDING, model=allocation_ai.MODEL, answers=asdict(answers), **fields,
    )
    db.add(suggestion)
    db.flush()
    write_audit(db, user, "strategy_suggested", {
        "id": suggestion.id, "targets": {t["symbol"]: t["target_pct"] for t in suggestion.targets},
        "deep_research": answers.deep_research,
    })
    db.commit()
    return _view(suggestion)


@router.get("/latest", response_model=AgentSuggestionView | None)
def latest_suggestion(user: User = Depends(current_user), db: Session = Depends(get_db)):
    suggestion = db.scalar(
        select(AgentAllocationSuggestion)
        .where(AgentAllocationSuggestion.user_id == user.id)
        .order_by(AgentAllocationSuggestion.created_at.desc(), AgentAllocationSuggestion.id.desc())
        .limit(1)
    )
    return _view(suggestion) if suggestion else None


def _own_pending(db: Session, user: User, suggestion_id: int) -> AgentAllocationSuggestion:
    suggestion = db.scalar(select(AgentAllocationSuggestion).where(
        AgentAllocationSuggestion.id == suggestion_id, AgentAllocationSuggestion.user_id == user.id,
    ))
    if suggestion is None:
        raise http_error(404, "suggestion_not_found")
    if suggestion.status != PENDING:
        raise http_error(409, "suggestion_not_pending")
    return suggestion


@router.post("/{suggestion_id}/apply", response_model=AgentStrategyValues)
def apply_suggestion(suggestion_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    suggestion = _own_pending(db, user, suggestion_id)
    targets = {t["symbol"]: t["target_pct"] for t in suggestion.targets}
    changes = replace_targets(db, user, targets)
    if changes:
        write_audit(db, user, "strategy_changed", {**changes, "source": "ai", "suggestion_id": suggestion.id})
    suggestion.status = APPLIED
    suggestion.decided_at = utcnow()
    db.commit()
    return strategy_view(db, user)


@router.post("/{suggestion_id}/discard", response_model=AgentSuggestionView)
def discard_suggestion(suggestion_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    suggestion = _own_pending(db, user, suggestion_id)
    suggestion.status = DISCARDED
    suggestion.decided_at = utcnow()
    db.commit()
    return _view(suggestion)
