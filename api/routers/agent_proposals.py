import asyncio
import logging
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from ib_async import IB
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from db import get_db
from db_models import AgentOrder, AgentProposal, BrokerConnection, User
from models import AgentOrderView, AgentProposalView, ConfirmProposalRequest, SkippedTargetView
from routers.agent import load_settings, load_strategy, load_targets, require_password, write_audit
from routers.auth import current_user
from routers.broker import open_gateway, user_connection
from routers.settings import provider_clients
from services import ibkr, markets, pricing
from services.agent_limits import limit_caps
from services.api_keys import ProviderClients
from services.agent_spending import Spending, committed_eur, spending
from services.messages import Message, http_error, message
from services.proposal import ProposalError, plan_purchase, reason, require_strategy
from services.risk import ProposedOrder, RiskContext, RiskLimits, check_order, effective_limits

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/agent/proposals", tags=["agent"])

PROPOSAL_TTL = timedelta(hours=24)
PROPOSALS_MAX = 100
CHECKED_AT_CONFIRMATION = frozenset({"market_closed"})
TRIGGER_MANUAL = "manual"
TRIGGER_SCHEDULE = "schedule"
PENDING = "pending"
BLOCKED = "blocked"
REJECTED = "rejected"
EXPIRED = "expired"
CONFIRMED = "confirmed"
ORDER_SUBMITTING = "Submitting"
ORDER_ERROR = "Error"
BASE_CURRENCY = "EUR"


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def expire_stale(db: Session, user: User, now: datetime) -> None:
    db.execute(
        update(AgentProposal)
        .where(AgentProposal.user_id == user.id, AgentProposal.status == PENDING, AgentProposal.expires_at <= now)
        .values(status=EXPIRED)
    )


def _spending(db: Session, user: User, now: datetime) -> Spending:
    return spending(db.scalars(select(AgentOrder).where(AgentOrder.user_id == user.id)), now)


def _native_price(symbol: str, clients: ProviderClients) -> float | None:
    return pricing.stock_price(symbol, markets.market_for(symbol).currency, {}, clients)


async def _prices(symbols: list[str], clients: ProviderClients) -> dict[str, float]:
    prices = await asyncio.gather(*(asyncio.to_thread(_native_price, s, clients) for s in symbols))
    missing = [s for s, price in zip(symbols, prices) if price is None]
    if missing:
        raise ProposalError("price_missing", symbols=missing)
    return dict(zip(symbols, prices))


async def _fx_to_eur(currency: str) -> float | None:
    if currency == BASE_CURRENCY:
        return 1.0
    return await asyncio.to_thread(pricing.forex_rate, currency, BASE_CURRENCY)


async def _fx_rates(symbols: list[str]) -> dict[str, float]:
    rates = {}
    for currency in sorted({markets.market_for(s).currency for s in symbols}):
        rate = await _fx_to_eur(currency)
        if rate is None:
            raise ProposalError("fx_missing", currency=currency)
        rates[currency] = rate
    return rates


def _holdings(snapshot: ibkr.IbAccountSnapshot) -> dict[str, float]:
    held: dict[str, float] = {}
    for p in snapshot.positions:
        symbol = markets.app_symbol(p.symbol, p.currency) if p.sec_type == "STK" else None
        if symbol is not None:
            held[symbol] = held.get(symbol, 0.0) + p.quantity
    return held


def _proposed_order(symbol: str, contract: ibkr.IbContract, primary_exchange: str, quantity: int, limit_price: float) -> ProposedOrder:
    return ProposedOrder(
        symbol=symbol, sec_type="STK", currency=contract.currency, primary_exchange=primary_exchange,
        stock_type=contract.stock_type, side="BUY", order_type="LMT", quantity=quantity, limit_price=limit_price,
    )


async def _draft(
    ib: IB,
    connection: BrokerConnection,
    targets: dict[str, float],
    amount_eur: float,
    limits: RiskLimits,
    spending: Spending,
    clients: ProviderClients,
) -> dict:
    quantities = _holdings(ibkr.account_snapshot(ib, connection.account_id))
    prices = await _prices(list(targets), clients)
    rates = await _fx_rates(list(targets))

    plan = plan_purchase(targets, quantities, prices, rates, amount_eur, limits.max_price_deviation_pct)
    contract = await ibkr.contract_details(ib, plan.symbol)
    if contract is None:
        raise ProposalError("unknown_ticker", plan.skipped, symbol=plan.symbol)

    fx_to_eur = rates[plan.currency]
    order = _proposed_order(plan.symbol, contract, contract.primary_exchange, plan.quantity, plan.limit_price)
    context = RiskContext(
        last_price=plan.last_price,
        fx_to_eur=fx_to_eur,
        spent_this_month_eur=spending.this_month_eur,
        spent_total_eur=spending.total_eur,
        position_value_eur=quantities.get(plan.symbol, 0.0) * plan.last_price * fx_to_eur,
        trades_today=spending.trades_today,
        market_open=False,
    )
    result = check_order(order, limits, context)
    violations = [v.as_dict() for v in result.violations if v.code not in CHECKED_AT_CONFIRMATION]
    return dict(
        status=BLOCKED if violations else PENDING,
        symbol=plan.symbol,
        primary_exchange=contract.primary_exchange,
        currency=plan.currency,
        quantity=plan.quantity,
        limit_price=plan.limit_price,
        last_price=plan.last_price,
        fx_to_eur=fx_to_eur,
        amount_eur=result.order_value_eur,
        reason=reason(plan).as_dict(),
        violations=violations,
        skipped=[asdict(s) for s in plan.skipped],
    )


def _blocked(blocked_by: Message, skipped: list | None = None) -> dict:
    return dict(status=BLOCKED, reason=None, violations=[blocked_by.as_dict()], skipped=[asdict(s) for s in skipped or []])


def _view(p: AgentProposal) -> AgentProposalView:
    return AgentProposalView(
        id=p.id, created_at=p.created_at, expires_at=p.expires_at, decided_at=p.decided_at,
        trigger=p.trigger, status=p.status, symbol=p.symbol, primary_exchange=p.primary_exchange, currency=p.currency,
        quantity=p.quantity, limit_price=p.limit_price, last_price=p.last_price, fx_to_eur=p.fx_to_eur,
        amount_eur=p.amount_eur, reason=p.reason, violations=p.violations,
        skipped=[SkippedTargetView(**s) for s in p.skipped],
    )


def pending_proposal(db: Session, user: User) -> AgentProposal | None:
    return db.scalar(select(AgentProposal).where(AgentProposal.user_id == user.id, AgentProposal.status == PENDING))


@router.get("", response_model=list[AgentProposalView])
def list_proposals(
    limit: int = Query(default=20, ge=1, le=PROPOSALS_MAX),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    expire_stale(db, user, utcnow())
    db.commit()
    proposals = db.scalars(
        select(AgentProposal)
        .where(AgentProposal.user_id == user.id)
        .order_by(AgentProposal.created_at.desc(), AgentProposal.id.desc())
        .limit(limit)
    )
    return [_view(p) for p in proposals]


@router.post("/run", response_model=AgentProposalView, status_code=201)
async def run_proposal(
    connection: BrokerConnection = Depends(user_connection),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clients: ProviderClients = Depends(provider_clients),
):
    now = utcnow()
    expire_stale(db, user, now)
    if pending_proposal(db, user) is not None:
        db.commit()
        raise http_error(409, "proposal_pending_exists")
    return _view(await create_proposal(db, user, connection, clients, TRIGGER_MANUAL, now))


async def create_proposal(
    db: Session, user: User, connection: BrokerConnection, clients: ProviderClients, trigger: str, now: datetime,
) -> AgentProposal:
    limits = effective_limits(load_settings(db, user), limit_caps())
    strategy = load_strategy(db, user)
    targets = {t.symbol: t.target_pct for t in load_targets(db, user)}

    if limits.kill_switch:
        fields = _blocked(message("kill_switch"))
    else:
        try:
            require_strategy(targets, strategy.amount_per_proposal_eur)
            ib = await open_gateway(connection)
            try:
                fields = await _draft(
                    ib, connection, targets, strategy.amount_per_proposal_eur, limits, _spending(db, user, now), clients,
                )
            finally:
                ib.disconnect()
        except ProposalError as e:
            fields = _blocked(e.message, e.skipped)

    proposal = AgentProposal(
        user_id=user.id, created_at=now, expires_at=now + PROPOSAL_TTL if fields["status"] == PENDING else now,
        trigger=trigger, **fields,
    )
    db.add(proposal)
    db.flush()
    write_audit(db, user, "proposal_created", {
        "id": proposal.id, "status": proposal.status, "symbol": proposal.symbol, "quantity": proposal.quantity,
        "trigger": trigger,
    })
    db.commit()
    return proposal


def _own_pending(db: Session, user: User, proposal_id: int) -> AgentProposal:
    proposal = db.scalar(select(AgentProposal).where(AgentProposal.id == proposal_id, AgentProposal.user_id == user.id))
    if proposal is None:
        db.commit()
        raise http_error(404, "proposal_not_found")
    if proposal.status != PENDING:
        db.commit()
        raise http_error(409, "proposal_not_pending")
    return proposal


@router.post("/{proposal_id}/reject", response_model=AgentProposalView)
def reject_proposal(proposal_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    now = utcnow()
    expire_stale(db, user, now)
    proposal = _own_pending(db, user, proposal_id)
    proposal.status = REJECTED
    proposal.decided_at = now
    write_audit(db, user, "proposal_rejected", {"id": proposal.id, "symbol": proposal.symbol})
    db.commit()
    return _view(proposal)


def order_view(order: AgentOrder) -> AgentOrderView:
    return AgentOrderView(
        id=order.id, proposal_id=order.proposal_id, created_at=order.created_at, updated_at=order.updated_at,
        symbol=order.symbol, primary_exchange=order.primary_exchange, currency=order.currency, quantity=order.quantity,
        limit_price=order.limit_price, amount_eur=committed_eur(order), ib_order_id=order.ib_order_id,
        status=order.status, filled_quantity=order.filled_quantity, avg_fill_price=order.avg_fill_price,
        message=order.message,
    )


def apply_order_state(order: AgentOrder, state: ibkr.IbOrderState, now: datetime) -> None:
    order.status = state.status
    order.filled_quantity = state.filled
    if state.avg_fill_price is not None:
        order.avg_fill_price = state.avg_fill_price
    order.message = state.message[:500]
    order.updated_at = now


def _market_open(contract: ibkr.IbContract, now: datetime) -> bool:
    try:
        return markets.open_by_liquid_hours(contract.liquid_hours, contract.time_zone_id, now)
    except (ValueError, KeyError):
        logger.warning("Trading hours of %s unavailable", contract.symbol, exc_info=True)
        raise http_error(503, "trading_hours_missing", symbol=contract.symbol)


def _reject_confirmation(db: Session, user: User, proposal: AgentProposal, violations: list[dict]) -> None:
    write_audit(db, user, "confirm_blocked", {"id": proposal.id, "symbol": proposal.symbol, "violations": violations})
    db.commit()
    raise http_error(409, "confirm_blocked", violations=violations)


@router.post("/{proposal_id}/confirm", response_model=AgentOrderView)
async def confirm_proposal(
    proposal_id: int,
    body: ConfirmProposalRequest | None = None,
    connection: BrokerConnection = Depends(user_connection),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clients: ProviderClients = Depends(provider_clients),
):
    now = utcnow()
    expire_stale(db, user, now)
    proposal = _own_pending(db, user, proposal_id)
    if ibkr.trading_mode() == ibkr.LIVE_MODE:
        require_password(user, body.password if body else None, "password_required_live_order")
    limits = effective_limits(load_settings(db, user), limit_caps())
    if limits.kill_switch:
        _reject_confirmation(db, user, proposal, [message("kill_switch").as_dict()])

    ib = await open_gateway(connection, trading=True)
    try:
        contract = await ibkr.contract_details(ib, proposal.symbol)
        if contract is None:
            _reject_confirmation(db, user, proposal, [message("unknown_ticker", symbol=proposal.symbol).as_dict()])
        market_open = _market_open(contract, now)
        held = _holdings(ibkr.account_snapshot(ib, connection.account_id)).get(proposal.symbol, 0.0)
        last_price = await asyncio.to_thread(_native_price, proposal.symbol, clients)
        fx_to_eur = await _fx_to_eur(contract.currency)
        order = _proposed_order(proposal.symbol, contract, proposal.primary_exchange, proposal.quantity, proposal.limit_price)
        spent = _spending(db, user, now)
        context = RiskContext(
            last_price=last_price,
            fx_to_eur=fx_to_eur,
            spent_this_month_eur=spent.this_month_eur,
            spent_total_eur=spent.total_eur,
            position_value_eur=held * last_price * fx_to_eur if last_price and fx_to_eur else 0.0,
            trades_today=spent.trades_today,
            market_open=market_open,
        )
        result = check_order(order, limits, context)
        if not result.approved:
            _reject_confirmation(db, user, proposal, [v.as_dict() for v in result.violations])

        row = AgentOrder(
            user_id=user.id, proposal_id=proposal.id, created_at=now, updated_at=now,
            symbol=proposal.symbol, primary_exchange=proposal.primary_exchange, currency=contract.currency,
            quantity=proposal.quantity, limit_price=proposal.limit_price, fx_to_eur=fx_to_eur, status=ORDER_SUBMITTING,
            filled_quantity=0.0, message="",
        )
        proposal.status = CONFIRMED
        proposal.decided_at = now
        db.add(row)
        db.flush()
        write_audit(db, user, "order_submitted", {
            "id": row.id, "proposal_id": proposal.id, "symbol": row.symbol, "quantity": row.quantity,
            "limit_price": row.limit_price,
        })
        db.commit()

        try:
            ib_order_id, state = await ibkr.place_limit_buy(
                ib, connection, row.symbol, row.primary_exchange, row.quantity, row.limit_price,
                f"{ibkr.ORDER_REF_PREFIX}{row.id}",
            )
        except Exception as e:
            logger.exception("Placing order %s failed", row.id)
            row.status = ORDER_ERROR
            row.message = str(e)[:500]
            row.updated_at = utcnow()
            db.commit()
            raise http_error(502, "order_send_failed") from None
        row.ib_order_id = ib_order_id
        apply_order_state(row, state, utcnow())
        db.commit()
        return order_view(row)
    finally:
        ib.disconnect()
