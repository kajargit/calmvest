import asyncio
import math
import os
import time
from dataclasses import dataclass

from ib_async import IB, LimitOrder, Stock, Trade
from ib_async.util import UNSET_DOUBLE

from db_models import BrokerConnection
from services import markets

PAPER_ACCOUNT_PREFIX = "DU"
PAPER_MODE = "paper"
LIVE_MODE = "live"
TRADING_MODES = (PAPER_MODE, LIVE_MODE)
CONNECT_TIMEOUT_SECONDS = 10
ORDER_REF_PREFIX = "calmvest-"
ORDER_ACK_TIMEOUT_SECONDS = 5.0
ORDER_ACK_POLL_SECONDS = 0.2
UNACKNOWLEDGED_STATUSES = frozenset({"PendingSubmit", "ApiPending"})
REJECTED_STATUSES = frozenset({"Inactive", "Cancelled", "ApiCancelled"})
REJECT_REASON_TIMEOUT_SECONDS = 2.0


class AccountMismatchError(RuntimeError):
    pass


class AccountModeMismatchError(RuntimeError):
    pass


@dataclass(frozen=True)
class IbPosition:
    symbol: str
    sec_type: str
    currency: str
    quantity: float
    avg_cost: float
    market_price: float | None
    market_value: float | None
    unrealized_pnl: float | None


@dataclass(frozen=True)
class IbContract:
    symbol: str
    currency: str
    primary_exchange: str
    stock_type: str
    liquid_hours: str
    time_zone_id: str


@dataclass(frozen=True)
class IbOrderState:
    status: str
    filled: float
    avg_fill_price: float | None
    message: str


@dataclass(frozen=True)
class IbAccountSnapshot:
    account: str
    cash: dict[str, float]
    net_liquidation: dict[str, float]
    positions: list[IbPosition]


def trading_mode() -> str:
    mode = os.environ.get("IB_TRADING_MODE")
    if not mode:
        raise RuntimeError("IB_TRADING_MODE environment variable is not set")
    if mode not in TRADING_MODES:
        raise RuntimeError(f"IB_TRADING_MODE must be '{PAPER_MODE}' or '{LIVE_MODE}', got {mode!r}")
    return mode


def is_paper_account(account_id: str) -> bool:
    return account_id.startswith(PAPER_ACCOUNT_PREFIX)


def require_account_for_mode(account_id: str) -> None:
    mode = trading_mode()
    if is_paper_account(account_id) != (mode == PAPER_MODE):
        raise AccountModeMismatchError(
            f"Account {account_id!r} does not match IB_TRADING_MODE={mode}: "
            f"paper mode needs a {PAPER_ACCOUNT_PREFIX}... account, live mode a live account"
        )


def require_expected_accounts(accounts: list[str], expected: str) -> None:
    require_account_for_mode(expected)
    if accounts != [expected]:
        raise AccountMismatchError("IB Gateway is logged in to a different account than configured, refusing to continue")


def _connect_args(connection: BrokerConnection) -> dict:
    return {
        "host": connection.host, "port": connection.port, "clientId": connection.client_id,
        "timeout": CONNECT_TIMEOUT_SECONDS, "readonly": True, "raiseSyncErrors": True,
    }


def _verify_connected(ib: IB, connection: BrokerConnection) -> IB:
    try:
        require_expected_accounts(ib.managedAccounts(), connection.account_id)
    except Exception:
        ib.disconnect()
        raise
    return ib


def connect(connection: BrokerConnection) -> IB:
    require_account_for_mode(connection.account_id)
    ib = IB()
    ib.connect(**_connect_args(connection))
    return _verify_connected(ib, connection)


async def connect_async(connection: BrokerConnection) -> IB:
    require_account_for_mode(connection.account_id)
    ib = IB()
    await ib.connectAsync(**_connect_args(connection))
    return _verify_connected(ib, connection)


async def connect_trading_async(connection: BrokerConnection) -> IB:
    require_account_for_mode(connection.account_id)
    ib = IB()
    await ib.connectAsync(**{**_connect_args(connection), "readonly": False})
    return _verify_connected(ib, connection)


def _values_by_currency(ib: IB, account: str, tag: str) -> dict[str, float]:
    return {
        value.currency: float(value.value)
        for value in ib.accountValues(account)
        if value.tag == tag and value.currency and value.currency != "BASE"
    }


def _reported(value: float) -> float | None:
    if value is None or math.isnan(value):
        return None
    return float(value)


def _market_price(value: float) -> float | None:
    price = _reported(value)
    return price if price is not None and price > 0 else None


def account_snapshot(ib: IB, account: str) -> IbAccountSnapshot:
    positions = []
    for item in ib.portfolio(account):
        price = _market_price(item.marketPrice)
        positions.append(IbPosition(
            symbol=item.contract.symbol,
            sec_type=item.contract.secType,
            currency=item.contract.currency,
            quantity=item.position,
            avg_cost=item.averageCost,
            market_price=price,
            market_value=_reported(item.marketValue) if price is not None else None,
            unrealized_pnl=_reported(item.unrealizedPNL) if price is not None else None,
        ))
    return IbAccountSnapshot(
        account=account,
        cash=_values_by_currency(ib, account, "$LEDGER-CashBalance"),
        net_liquidation=_values_by_currency(ib, account, "NetLiquidation"),
        positions=positions,
    )


async def contract_details(ib: IB, symbol: str) -> IbContract | None:
    market = markets.market_for(symbol)
    details = await ib.reqContractDetailsAsync(Stock(markets.ib_symbol(symbol), "SMART", market.currency))
    listed = {d.contract.primaryExchange: d for d in details}
    for exchange in market.exchanges:
        if exchange in listed:
            found = listed[exchange]
            return IbContract(
                symbol=symbol, currency=market.currency, primary_exchange=exchange, stock_type=found.stockType,
                liquid_hours=found.liquidHours, time_zone_id=found.timeZoneId,
            )
    return None


def _filled(trade: Trade) -> float:
    reported = trade.order.filledQuantity
    from_order = float(reported) if reported != UNSET_DOUBLE else 0.0
    return max(float(trade.orderStatus.filled or 0.0), from_order)


def _errors(trade: Trade) -> list[str]:
    return [entry.message for entry in trade.log if entry.errorCode]


async def _wait(condition, timeout: float) -> None:
    deadline = time.monotonic() + timeout
    while not condition() and time.monotonic() < deadline:
        await asyncio.sleep(ORDER_ACK_POLL_SECONDS)


def order_state(trade: Trade) -> IbOrderState:
    errors = _errors(trade)
    avg = trade.orderStatus.avgFillPrice
    return IbOrderState(
        status=trade.orderStatus.status,
        filled=_filled(trade),
        avg_fill_price=float(avg) if avg and avg > 0 else None,
        message="; ".join(errors),
    )


async def place_limit_buy(
    ib: IB, connection: BrokerConnection, symbol: str, primary_exchange: str, quantity: int, limit_price: float, order_ref: str,
) -> tuple[int, IbOrderState]:
    require_account_for_mode(connection.account_id)
    currency = markets.market_for(symbol).currency
    [contract] = await ib.qualifyContractsAsync(
        Stock(markets.ib_symbol(symbol), "SMART", currency, primaryExchange=primary_exchange),
    )
    if contract is None or isinstance(contract, list):
        raise RuntimeError(f"Contract {symbol} could not be qualified")
    order = LimitOrder(
        "BUY", quantity, limit_price,
        account=connection.account_id, tif="DAY", outsideRth=False, orderRef=order_ref,
    )
    trade = ib.placeOrder(contract, order)
    await _wait(lambda: trade.orderStatus.status not in UNACKNOWLEDGED_STATUSES, ORDER_ACK_TIMEOUT_SECONDS)
    if trade.orderStatus.status in REJECTED_STATUSES:
        await _wait(lambda: bool(_errors(trade)), REJECT_REASON_TIMEOUT_SECONDS)
    return trade.order.orderId, order_state(trade)


async def order_states(ib: IB) -> dict[str, IbOrderState]:
    trades = [*await ib.reqAllOpenOrdersAsync(), *await ib.reqCompletedOrdersAsync(apiOnly=True)]
    return {t.order.orderRef: order_state(t) for t in trades if t.order.orderRef.startswith(ORDER_REF_PREFIX)}
