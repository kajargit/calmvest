# calmvest-api

FastAPI backend for Calmvest: REST API for market data, portfolio, watchlist, AI analysis and the investment agent.

## Stack

- **Python 3.11+** and **FastAPI** — REST API
- **uv** — dependencies and virtual environment
- **SQLAlchemy** and **Alembic** — SQLite database and migrations
- **Finnhub** — US stocks (price, profile, metrics, news, insider transactions, earnings, IPO calendar)
- **yfinance** — Baltic (`.TL`, `.RG`, `.VS`) and Xetra (`.DE`) tickers, price targets, ETFs, FX, metals, VIX
- **Claude API (Anthropic)** — AI analysis and explanations in the user's language
- **ib_async** — Interactive Brokers (IB Gateway), paper by default, live with `IB_TRADING_MODE=live`

## Quick start

```bash
cd api
uv sync

# Server settings in the repository root (Windows cmd: copy ..\.env.example ..\.env)
cp ../.env.example ../.env

uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env uvicorn main:app --reload
uv run pytest
```

API: **http://localhost:8000**, interactive documentation: **http://localhost:8000/docs**

## Environment

`.env` holds only server settings. All of them are required; the API refuses to start and lists what is missing:

```env
DATABASE_URL=sqlite:///../data/calmvest.db  # SQLAlchemy URL
SESSION_COOKIE_SECURE=false           # true behind HTTPS, false for plain HTTP
IB_TRADING_MODE=paper                 # paper (DU... accounts) or live (real money, live accounts)
AGENT_MAX_TOTAL_EUR=10000             # cap for the agent's total budget (the UI cannot set more)
AGENT_MAX_MONTHLY_EUR=1000            # cap for monthly purchases
AGENT_MAX_TRADE_EUR=500               # cap for a single order
```

Finnhub and Anthropic API keys are user settings in the database (`user_api_keys`), not environment variables.
An endpoint that needs a missing key answers `409 {"code": "api_key_missing", "params": {"provider": ...}}`.

## Users

The first and only account is created on the start page (`/auth/setup`). Command-line alternative:

```bash
uv run --env-file ../.env python manage.py create-user <username>
```

Every endpoint except `/`, `/auth/login`, `/auth/logout` and `/auth/setup` requires a session (HttpOnly cookie).
`/auth/setup` creates the first and only user and works only while the database has no users.

The user's language (`et` or `en`) is stored in `users.language`; `GET /auth/me` returns it and
`PUT /auth/me/language` changes it. AI answers come in the user's language. Errors shown to the user have the form
`{"detail": {"code": "...", "params": {...}}}`; the UI turns them into text.

## Broker (Interactive Brokers)

The user connects their own IB Gateway in the app (Settings → IBKR connection, `PUT /broker/connection`, with
password). The Gateway must report exactly the connected account, and the account must match `IB_TRADING_MODE`:
paper mode accepts only `DU...` accounts, live mode only live accounts (`account_mode_mismatch` otherwise).
For diagnostics:

```bash
uv run --env-file ../.env python manage.py ib-check <username>
uv run --env-file ../.env python manage.py broker-connect <username> --host 127.0.0.1 --port 4002 --client-id 1 --account DU1234567
```

## Endpoints

### Stocks
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/search?q={query}` | Symbol search (US only) |
| GET | `/stocks/{ticker}/quote` | Current price |
| GET | `/stocks/{ticker}/profile` | Company profile |
| GET | `/stocks/{ticker}/metrics` | Key metrics (P/E, EPS, P/B, …) |
| GET | `/stocks/{ticker}/dividends` | Dividend history |
| GET | `/stocks/{ticker}/insider` | Insider transactions |
| GET | `/stocks/{ticker}/earnings` | Earnings calendar |
| GET | `/stocks/{ticker}/price-target` | Analyst price targets |
| GET | `/stocks/{ticker}/movement` | AI explanation of today's price move |
| GET | `/stocks/{ticker}/explain-metric` | AI explanation of a metric |
| GET | `/stocks/{ticker}/analysis` | AI analysis card |
| GET | `/stocks/{ticker}/news` | News with AI summary and sentiment |

### Portfolio and metals
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/portfolio` | Positions with current prices |
| POST | `/portfolio` | Add a position |
| PUT | `/portfolio/{position_id}` | Update a position |
| DELETE | `/portfolio/{position_id}` | Delete a position |
| GET | `/portfolio/analyze` | AI portfolio analysis (values in EUR) |
| GET | `/portfolio/forex` | EURUSD, GBPUSD, GBPEUR rates |
| GET | `/metals` | Gold and silver holdings |
| POST | `/metals` | Add a holding |
| PUT | `/metals/{metal_id}` | Update a holding |
| DELETE | `/metals/{metal_id}` | Delete a holding |
| GET | `/metals/prices` | Gold and silver prices per gram and ounce |

### Watchlist
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/watchlist` | Watchlist with prices |
| POST | `/watchlist` | Add a ticker |
| DELETE | `/watchlist/{ticker}` | Remove a ticker |
| GET | `/watchlist/dividends` | Dividends of watchlist tickers |
| GET | `/watchlist/earnings` | Upcoming earnings of watchlist tickers |
| GET | `/watchlist/news` | News feed of watchlist tickers |

### Market and IPO
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/market/indices` | Major indices (S&P 500, Nasdaq, Dow) |
| GET | `/market/sectors` | Sector overview from sector ETFs |
| GET | `/market/fear-greed` | Sentiment gauge (VIX, S&P 500 momentum, sector breadth) |
| GET | `/market/overview` | AI market overview |
| GET | `/ipo/calendar` | IPO calendar (next 90 days) |
| GET | `/ipo/describe` | AI IPO description |

### Broker
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/broker/account` | IBKR cash and positions (404 not connected, 503 Gateway not responding, 409 wrong account) |
| GET | `/broker/mode` | Server trading mode (`paper` or `live`) |
| GET | `/broker/connection` | The user's IBKR connection (404 not connected) |
| PUT | `/broker/connection` | Save the connection (password, account must match the mode; logged) |

### Settings
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/settings/api-keys` | Finnhub and Anthropic key status (configured, last 4 characters, time); the key is never returned |
| PUT | `/settings/api-keys/{provider}` | Save a key (password; the log keeps only the last 4 characters) |
| POST | `/settings/api-keys/{provider}/check` | Test request with the stored key (204; 404 missing, 422 rejected, 503 not responding) |
| GET | `/settings/agent` | Automatic proposals on/off |
| PUT | `/settings/agent` | Change automatic proposals (logged) |
| GET | `/settings/audit` | Settings log, newest first |

### Agent
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/agent/settings` | Limits, kill switch and server caps |
| PUT | `/agent/settings` | Change limits (raising needs the password; above the `.env` cap → 422) |
| POST | `/agent/kill-switch` | Kill switch on (always) / off (needs the password) |
| GET | `/agent/strategy` | Target allocation (US stocks `AAPL`, Xetra `VWCE.DE`; total 100 %) and amount per proposal |
| PUT | `/agent/strategy` | Change the strategy (amount ≤ current trade maximum; invalid → 422) |
| POST | `/agent/strategy/suggestions` | AI target allocation (Claude Opus 5.5 → IBKR check → Finnhub data → optional web search → allocation) |
| GET | `/agent/strategy/suggestions/latest` | Latest AI suggestion |
| POST | `/agent/strategy/suggestions/{id}/apply` | Apply the AI suggestion (replaces the allocation) |
| POST | `/agent/strategy/suggestions/{id}/discard` | Discard the AI suggestion |
| GET | `/agent/proposals` | Proposals, newest first (pending over 24 h → expired) |
| POST | `/agent/proposals/run` | Make a proposal now (needs the Gateway; pending proposal exists → 409) |
| POST | `/agent/proposals/{id}/reject` | Reject a pending proposal |
| POST | `/agent/proposals/{id}/confirm` | Confirm: market open, fresh price, risk check again → day limit order (live mode: needs the password) |
| GET | `/agent/orders` | Orders, newest first |
| POST | `/agent/orders/refresh` | Refresh order status from IBKR |
| GET | `/agent/audit` | Agent audit log, newest first |

## Project layout

```
api/
├── main.py                 # FastAPI app, CORS, lifespan (agent scheduler), search and IPO endpoints
├── models.py               # Pydantic models
├── db_models.py            # SQLAlchemy tables
├── manage.py               # CLI: create-user, broker-connect, ib-check
├── agent_scheduler.py      # Automatic proposals for users who turned them on
├── alembic/versions/       # Migrations
├── routers/
│   ├── auth.py             # Setup, sign-in, sessions, language
│   ├── stocks.py, analysis.py, news.py, market.py, watchlist.py
│   ├── portfolio.py, metals.py
│   ├── broker.py           # IBKR connection and account
│   ├── settings.py         # API keys, automatic proposals, settings log, ProviderClients dependency
│   └── agent*.py           # Limits, strategy, proposals, orders, AI suggestion
└── services/
    ├── api_keys.py         # Per-user clients (ProviderClients), key check
    ├── finnhub_service.py  # FinnhubService (US stocks)
    ├── yfinance_service.py # yfinance (Baltic/Xetra, ETFs, FX), Google News RSS
    ├── claude_service.py   # ClaudeService (Haiku 5.5, Sonnet 5.5)
    ├── allocation_ai.py    # AI target allocation (Opus 5.5)
    ├── ibkr.py             # IB Gateway, trading mode and account checks
    └── risk.py, proposal.py, pricing.py, …
```

## Data storage

Data is in SQLite (`DATABASE_URL`); Alembic manages the schema (`alembic/versions/`). Tables: `users`, `sessions`,
`watchlist`, `portfolio`, `metals`, `user_api_keys`, `broker_connections`, `settings_audit_log`, `agent_*`. All data
tables belong to a user (`user_id`). API keys are stored as plain text.

## Baltic and Xetra tickers

Ticker format: `TSM1T.TL` (Tallinn), `SAB.RG` (Riga), `TEO1L.VS` (Vilnius), `VWCE.DE` (Xetra, EUR). The suffix
routes them to yfinance; they need no Finnhub key. The symbol search supports US stocks only.

## Limitations

- No price chart: Finnhub's free tier blocks `/stock/candle`
- No earnings, insider transactions or price targets for Baltic stocks (not in yfinance)
- Prices are delayed by ~15 minutes (free APIs)
