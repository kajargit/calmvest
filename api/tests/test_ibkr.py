import asyncio
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

import manage
from db import make_engine
from db_models import Base, BrokerConnection, User
from services import ibkr

ACCOUNT = "DU123"


LIVE_ACCOUNT = "U123"


@pytest.fixture
def paper_mode(monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "paper")


@pytest.fixture
def live_mode(monkeypatch):
    monkeypatch.setenv("IB_TRADING_MODE", "live")


@pytest.fixture
def engine(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    engine = make_engine(url)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([User(username="alice", password_hash="x"), User(username="bob", password_hash="x")])
        session.commit()
    yield engine
    engine.dispose()


class FakeIB:
    def __init__(self, accounts, values=(), positions=()):
        self._accounts = list(accounts)
        self._values = list(values)
        self._positions = list(positions)
        self.connect_kwargs = None
        self.disconnected = False

    def connect(self, *args, **kwargs):
        self.connect_kwargs = kwargs

    def managedAccounts(self):
        return self._accounts

    def accountValues(self, account=""):
        return [v for v in self._values if v.account == account]

    def portfolio(self, account=""):
        return [p for p in self._positions if p.account == account]

    def disconnect(self):
        self.disconnected = True


def _connection(account_id=ACCOUNT, client_id=1):
    return BrokerConnection(host="127.0.0.1", port=4002, client_id=client_id, account_id=account_id)


def _value(tag, value, currency, account=ACCOUNT):
    return SimpleNamespace(account=account, tag=tag, value=value, currency=currency, modelCode="")


def _position(symbol, quantity, avg_cost, account=ACCOUNT, market_price=200.0):
    contract = SimpleNamespace(symbol=symbol, secType="STK", currency="USD")
    return SimpleNamespace(
        account=account, contract=contract, position=quantity, averageCost=avg_cost,
        marketPrice=market_price, marketValue=market_price * quantity,
        unrealizedPNL=(market_price - avg_cost) * quantity, realizedPNL=0.0,
    )


def _connections(engine) -> dict[str, BrokerConnection]:
    with Session(engine) as session:
        rows = session.execute(select(User.username, BrokerConnection).join(BrokerConnection))
        return {username: connection for username, connection in rows}


def test_trading_mode_paper(paper_mode):
    assert ibkr.trading_mode() == "paper"


def test_trading_mode_fails_when_missing(monkeypatch):
    monkeypatch.delenv("IB_TRADING_MODE", raising=False)
    with pytest.raises(RuntimeError, match="IB_TRADING_MODE"):
        ibkr.trading_mode()


def test_trading_mode_live(live_mode):
    assert ibkr.trading_mode() == "live"


@pytest.mark.parametrize("value", ["Paper", "LIVE", "true", "false"])
def test_trading_mode_rejects_unknown(monkeypatch, value):
    monkeypatch.setenv("IB_TRADING_MODE", value)
    with pytest.raises(RuntimeError, match="IB_TRADING_MODE"):
        ibkr.trading_mode()


def test_require_expected_accounts_accepts_match(paper_mode):
    ibkr.require_expected_accounts([ACCOUNT], ACCOUNT)


@pytest.mark.parametrize("accounts", [["DU999"], [ACCOUNT, "DU999"], [], [LIVE_ACCOUNT]])
def test_require_expected_accounts_rejects_other(paper_mode, accounts):
    with pytest.raises(ibkr.AccountMismatchError, match="different account"):
        ibkr.require_expected_accounts(accounts, ACCOUNT)


def test_paper_mode_rejects_live_account(paper_mode):
    with pytest.raises(ibkr.AccountModeMismatchError, match="paper mode needs a DU"):
        ibkr.require_expected_accounts([LIVE_ACCOUNT], LIVE_ACCOUNT)


def test_live_mode_accepts_live_account(live_mode):
    ibkr.require_expected_accounts([LIVE_ACCOUNT], LIVE_ACCOUNT)


def test_live_mode_rejects_paper_account(live_mode):
    with pytest.raises(ibkr.AccountModeMismatchError, match="IB_TRADING_MODE=live"):
        ibkr.require_expected_accounts([ACCOUNT], ACCOUNT)


def test_connect_refuses_account_of_other_mode_before_connecting(live_mode, monkeypatch):
    fake = FakeIB([ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    with pytest.raises(ibkr.AccountModeMismatchError):
        ibkr.connect(_connection())
    assert fake.connect_kwargs is None


def test_connect_uses_readonly_and_connection_settings(paper_mode, monkeypatch):
    fake = FakeIB([ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    assert ibkr.connect(_connection(client_id=7)) is fake
    assert fake.connect_kwargs["readonly"] is True
    assert fake.connect_kwargs["clientId"] == 7
    assert not fake.disconnected


def test_connect_disconnects_on_wrong_account(paper_mode, monkeypatch):
    fake = FakeIB(["DU999"])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    with pytest.raises(RuntimeError, match="different account"):
        ibkr.connect(_connection())
    assert fake.disconnected


def test_connect_refuses_without_trading_mode(monkeypatch):
    monkeypatch.delenv("IB_TRADING_MODE", raising=False)
    fake = FakeIB([ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    with pytest.raises(RuntimeError, match="IB_TRADING_MODE"):
        ibkr.connect(_connection())
    assert fake.connect_kwargs is None


def test_account_snapshot_collects_cash_and_positions():
    fake = FakeIB(
        [ACCOUNT],
        values=[
            _value("$LEDGER-CashBalance", "1000.5", "USD"),
            _value("$LEDGER-CashBalance", "25", "EUR"),
            _value("$LEDGER-CashBalance", "1030", "BASE"),
            _value("$LEDGER-TotalCashBalance", "1030", "EUR"),
            _value("NetLiquidation", "1500", "EUR"),
            _value("$LEDGER-CashBalance", "999", "USD", account="DU999"),
        ],
        positions=[_position("AAPL", 2, 190.25), _position("MSFT", 1, 400, account="DU999")],
    )
    snapshot = ibkr.account_snapshot(fake, ACCOUNT)
    assert snapshot.cash == {"USD": 1000.5, "EUR": 25.0}
    assert snapshot.net_liquidation == {"EUR": 1500.0}
    assert snapshot.positions == [ibkr.IbPosition("AAPL", "STK", "USD", 2, 190.25, 200.0, 400.0, 19.5)]


@pytest.mark.parametrize("market_price", [float("nan"), 0.0, -1.0])
def test_account_snapshot_marks_missing_market_price(market_price):
    fake = FakeIB([ACCOUNT], positions=[_position("AAPL", 2, 190.25, market_price=market_price)])
    position = ibkr.account_snapshot(fake, ACCOUNT).positions[0]
    assert (position.market_price, position.market_value, position.unrealized_pnl) == (None, None, None)
    assert position.avg_cost == 190.25


def test_broker_connect_accepts_live_account_in_live_mode(engine, live_mode):
    manage.broker_connect("alice", "127.0.0.1", 4001, 1, LIVE_ACCOUNT)
    assert _connections(engine)["alice"].account_id == LIVE_ACCOUNT


def test_broker_connect_rejects_paper_account_in_live_mode(engine, live_mode):
    with pytest.raises(SystemExit):
        manage.broker_connect("alice", "127.0.0.1", 4001, 1, ACCOUNT)
    assert _connections(engine) == {}


def test_broker_connect_creates_and_updates(engine, paper_mode):
    manage.broker_connect("alice", "127.0.0.1", 4002, 1, ACCOUNT)
    manage.broker_connect("alice", "127.0.0.1", 4003, 2, "DU456")
    connections = _connections(engine)
    assert set(connections) == {"alice"}
    assert (connections["alice"].port, connections["alice"].client_id, connections["alice"].account_id) == (4003, 2, "DU456")


def test_broker_connect_keeps_users_separate(engine, paper_mode):
    manage.broker_connect("alice", "127.0.0.1", 4002, 1, ACCOUNT)
    manage.broker_connect("bob", "127.0.0.1", 4012, 1, "DU456")
    connections = _connections(engine)
    assert connections["alice"].account_id == ACCOUNT
    assert connections["bob"].account_id == "DU456"


@pytest.mark.parametrize("username, port, account", [
    ("alice", 4002, "U123"),
    ("alice", 0, ACCOUNT),
    ("puudub", 4002, ACCOUNT),
])
def test_broker_connect_rejects_invalid(engine, paper_mode, username, port, account):
    with pytest.raises(SystemExit):
        manage.broker_connect(username, "127.0.0.1", port, 1, account)
    assert _connections(engine) == {}


def test_ib_check_prints_snapshot_and_disconnects(engine, paper_mode, monkeypatch, capsys):
    manage.broker_connect("alice", "127.0.0.1", 4002, 1, ACCOUNT)
    fake = FakeIB([ACCOUNT], values=[_value("$LEDGER-CashBalance", "100", "EUR")], positions=[_position("AAPL", 2, 190.25)])
    used = {}

    def fake_connect(connection):
        used["connection"] = connection
        return fake

    monkeypatch.setattr(ibkr, "connect", fake_connect)
    manage.ib_check("alice")
    out = capsys.readouterr().out
    assert used["connection"].account_id == ACCOUNT
    assert f"Konto: {ACCOUNT}" in out
    assert "100.00 EUR" in out
    assert "AAPL (STK): 2 @ 190.25 USD, turuhind 200.00" in out
    assert fake.disconnected


def test_ib_check_exits_without_connection(engine):
    with pytest.raises(SystemExit, match="ei ole brokeri ühendust"):
        manage.ib_check("bob")


def test_ib_check_exits_when_gateway_unreachable(engine, paper_mode, monkeypatch):
    manage.broker_connect("alice", "127.0.0.1", 4002, 1, ACCOUNT)

    def refuse(connection):
        raise ConnectionRefusedError("refused")

    monkeypatch.setattr(ibkr, "connect", refuse)
    with pytest.raises(SystemExit, match="IB Gateway ei vasta"):
        manage.ib_check("alice")


class FakeTradingIB(FakeIB):
    def __init__(self, accounts, status="Submitted", late_error=None, details=()):
        super().__init__(accounts)
        self.status = status
        self.late_error = late_error
        self.details = list(details)
        self.placed = None
        self.details_request = None

    async def reqContractDetailsAsync(self, contract):
        self.details_request = contract
        return self.details

    async def connectAsync(self, *args, **kwargs):
        self.connect_kwargs = kwargs

    async def qualifyContractsAsync(self, contract):
        return [contract]

    def placeOrder(self, contract, order):
        order.orderId = 42
        self.placed = (contract, order)
        log = []
        if self.late_error:
            entry = SimpleNamespace(message=self.late_error, errorCode=201)
            asyncio.get_running_loop().call_later(0.05, log.append, entry)
        return SimpleNamespace(
            contract=contract, order=order, log=log,
            orderStatus=SimpleNamespace(status=self.status, filled=0.0, avgFillPrice=0.0),
        )


def _details(primary_exchange, stock_type="ETF"):
    return SimpleNamespace(
        contract=SimpleNamespace(primaryExchange=primary_exchange), stockType=stock_type,
        liquidHours="20261207:0900-20261207:1730", timeZoneId="MET",
    )


def _trade(status, filled=0.0, filled_quantity=ibkr.UNSET_DOUBLE, avg=0.0, log=()):
    return SimpleNamespace(
        order=SimpleNamespace(filledQuantity=filled_quantity, orderRef="calmvest-1"),
        orderStatus=SimpleNamespace(status=status, filled=filled, avgFillPrice=avg),
        log=list(log),
    )


def test_connect_trading_is_not_readonly(paper_mode, monkeypatch):
    fake = FakeTradingIB([ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    assert asyncio.run(ibkr.connect_trading_async(_connection())) is fake
    assert fake.connect_kwargs["readonly"] is False


def test_connect_trading_refuses_non_paper_account(paper_mode, monkeypatch):
    fake = FakeTradingIB([LIVE_ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    with pytest.raises(ibkr.AccountModeMismatchError):
        asyncio.run(ibkr.connect_trading_async(_connection(account_id=LIVE_ACCOUNT)))
    assert fake.connect_kwargs is None


def test_connect_trading_live_account_in_live_mode(live_mode, monkeypatch):
    fake = FakeTradingIB([LIVE_ACCOUNT])
    monkeypatch.setattr(ibkr, "IB", lambda: fake)
    assert asyncio.run(ibkr.connect_trading_async(_connection(account_id=LIVE_ACCOUNT))) is fake
    assert fake.connect_kwargs["readonly"] is False


def test_place_limit_buy_sends_day_limit_order(paper_mode):
    fake = FakeTradingIB([ACCOUNT])
    order_id, state = asyncio.run(ibkr.place_limit_buy(fake, _connection(), "VOO", "ARCA", 2, 100.5, "calmvest-9"))
    contract, order = fake.placed
    assert (contract.symbol, contract.exchange, contract.currency, contract.primaryExchange) == ("VOO", "SMART", "USD", "ARCA")
    assert (order.action, order.orderType, order.totalQuantity, order.lmtPrice) == ("BUY", "LMT", 2, 100.5)
    assert (order.account, order.tif, order.outsideRth, order.orderRef) == (ACCOUNT, "DAY", False, "calmvest-9")
    assert order_id == 42
    assert state.status == "Submitted"


def test_place_limit_buy_sends_xetra_order_in_eur(paper_mode):
    fake = FakeTradingIB([ACCOUNT])
    asyncio.run(ibkr.place_limit_buy(fake, _connection(), "VWCE.DE", "IBIS", 1, 120.5, "calmvest-3"))
    contract, _ = fake.placed
    assert (contract.symbol, contract.exchange, contract.currency, contract.primaryExchange) == ("VWCE", "SMART", "EUR", "IBIS")


def test_rejected_order_waits_for_reason(paper_mode):
    fake = FakeTradingIB([ACCOUNT], status="Inactive", late_error="No Trading Permission, Customer Ineligible")
    _, state = asyncio.run(ibkr.place_limit_buy(fake, _connection(), "VOO", "ARCA", 1, 100.0, "calmvest-1"))
    assert (state.status, state.message) == ("Inactive", "No Trading Permission, Customer Ineligible")


def test_rejected_order_without_reason_gives_up(paper_mode, monkeypatch):
    monkeypatch.setattr(ibkr, "REJECT_REASON_TIMEOUT_SECONDS", 0.1)
    fake = FakeTradingIB([ACCOUNT], status="Cancelled")
    _, state = asyncio.run(ibkr.place_limit_buy(fake, _connection(), "VOO", "ARCA", 1, 100.0, "calmvest-1"))
    assert (state.status, state.message) == ("Cancelled", "")


def test_contract_details_prefers_xetra_listing():
    fake = FakeTradingIB([ACCOUNT], details=[_details("IBIS2"), _details("IBIS"), _details("GETTEX")])
    contract = asyncio.run(ibkr.contract_details(fake, "VWCE.DE"))
    assert (fake.details_request.symbol, fake.details_request.currency) == ("VWCE", "EUR")
    assert contract == ibkr.IbContract(
        symbol="VWCE.DE", currency="EUR", primary_exchange="IBIS", stock_type="ETF",
        liquid_hours="20261207:0900-20261207:1730", time_zone_id="MET",
    )


def test_contract_details_reports_us_stock_type():
    fake = FakeTradingIB([ACCOUNT], details=[_details("ARCA", stock_type="ETF")])
    contract = asyncio.run(ibkr.contract_details(fake, "VOO"))
    assert (contract.currency, contract.primary_exchange, contract.stock_type) == ("USD", "ARCA", "ETF")


@pytest.mark.parametrize("details", [[], [_details("GETTEX")]])
def test_contract_details_without_allowed_listing_is_none(details):
    assert asyncio.run(ibkr.contract_details(FakeTradingIB([ACCOUNT], details=details), "VWCE.DE")) is None


def test_place_limit_buy_refuses_non_paper_account(paper_mode):
    fake = FakeTradingIB([LIVE_ACCOUNT])
    with pytest.raises(ibkr.AccountModeMismatchError):
        asyncio.run(ibkr.place_limit_buy(fake, _connection(account_id=LIVE_ACCOUNT), "VOO", "ARCA", 1, 100.0, "calmvest-1"))
    assert fake.placed is None


def test_place_limit_buy_refuses_paper_account_in_live_mode(live_mode):
    fake = FakeTradingIB([ACCOUNT])
    with pytest.raises(ibkr.AccountModeMismatchError):
        asyncio.run(ibkr.place_limit_buy(fake, _connection(), "VOO", "ARCA", 1, 100.0, "calmvest-1"))
    assert fake.placed is None


def test_order_state_collects_fill_and_errors():
    log = [SimpleNamespace(message="ok", errorCode=0), SimpleNamespace(message="API is read-only", errorCode=321)]
    state = ibkr.order_state(_trade("Filled", filled=2.0, avg=100.2, log=log))
    assert (state.status, state.filled, state.avg_fill_price, state.message) == ("Filled", 2.0, 100.2, "API is read-only")


def test_order_state_uses_completed_order_fill_quantity():
    state = ibkr.order_state(_trade("Cancelled", filled_quantity=1.0))
    assert (state.filled, state.avg_fill_price) == (1.0, None)
