# Calmvest — Architecture

C4 diagrams (Mermaid). One installation serves one user; the user's API keys and IBKR connection are stored in the
database and set in the app (Settings).

## C1 — System context

```mermaid
C4Context
  title System Context — Calmvest

  Person(investor, "Investor", "Private user tracking stocks, a portfolio and an optional trading agent (paper by default)")

  System(calmvest, "Calmvest", "Self-hosted investment assistant, English and Estonian UI")

  System_Ext(finnhub, "Finnhub API", "US stocks: price, profile, metrics, news, insider, earnings, IPO")
  System_Ext(yahoo, "Yahoo Finance (yfinance)", "Baltic and Xetra tickers, price targets, sector ETFs, FX, metals, VIX")
  System_Ext(gnews, "Google News RSS", "Extra headlines for Baltic and Xetra tickers")
  System_Ext(claude, "Claude API (Anthropic)", "All AI features")
  System_Ext(ibkr, "IB Gateway (Interactive Brokers)", "Paper or live account: positions, contracts, orders")

  Rel(investor, calmvest, "Uses", "Web browser")
  Rel(calmvest, finnhub, "Reads data", "REST/JSON, user's key")
  Rel(calmvest, yahoo, "Reads data", "yfinance library")
  Rel(calmvest, gnews, "Reads headlines", "RSS")
  Rel(calmvest, claude, "Sends prompts", "Anthropic SDK, user's key")
  Rel(calmvest, ibkr, "Reads account, sends confirmed orders", "IB API (ib_async)")
```

## C2 — Containers

```mermaid
C4Container
  title Container Diagram — Calmvest

  Person(investor, "Investor", "")

  System_Boundary(sys, "Calmvest (Docker Compose)") {
    Container(ui, "Web UI", "Vue 3, TypeScript, Vite, nginx", "Dashboard, stocks, portfolio, agent, learn, settings")
    Container(api, "API", "Python, FastAPI, uv", "REST API, sessions, agent scheduler, migrations on start")
    ContainerDb(db, "SQLite database", "SQLite, SQLAlchemy, Alembic", "./data/calmvest.db: user, sessions, portfolio, watchlist, metals, API keys, IBKR connection, agent, audit logs")
  }

  System_Ext(finnhub, "Finnhub API", "")
  System_Ext(yahoo, "Yahoo Finance", "")
  System_Ext(claude, "Claude API", "Haiku 5.5: quick explanations\nSonnet 5.5: analysis\nOpus 5.5: target allocation")
  System_Ext(ibkr, "IB Gateway", "Runs on the user's computer")

  Rel(investor, ui, "Uses", "HTTP(S)")
  Rel(ui, api, "Calls", "REST/JSON, session cookie")
  Rel(api, db, "Reads/writes", "SQL")
  Rel(api, finnhub, "Reads", "REST/JSON")
  Rel(api, yahoo, "Reads", "yfinance")
  Rel(api, claude, "Sends prompts", "Anthropic SDK")
  Rel(api, ibkr, "Connects", "host.docker.internal:4002 (paper) / 4001 (live)")
```

## C3 — API components

```mermaid
C4Component
  title Component Diagram — API

  Container_Boundary(api, "API") {
    Component(auth_r, "auth", "FastAPI router", "First-run setup, sign-in, sessions, language")
    Component(settings_r, "settings", "FastAPI router", "API keys, automatic proposals, settings log; ProviderClients dependency")
    Component(market_r, "stocks, news, analysis, market, watchlist", "FastAPI routers", "Market data and AI explanations")
    Component(portfolio_r, "portfolio, metals", "FastAPI routers", "Positions, valuation in EUR/USD/GBP, AI portfolio analysis")
    Component(broker_r, "broker", "FastAPI router", "IBKR connection and account")
    Component(agent_r, "agent, proposals, orders, suggestions", "FastAPI routers", "Limits, kill switch, strategy, proposals, confirmed orders, AI allocation")
    Component(scheduler, "agent_scheduler", "asyncio task", "Automatic proposals for users who turned them on")

    Component(clients, "api_keys.ProviderClients", "Python", "Per-user FinnhubService and ClaudeService from stored keys; missing key -> 409")
    Component(finnhub_svc, "FinnhubService", "Python", "Finnhub client wrapper")
    Component(claude_svc, "ClaudeService, allocation_ai", "Python", "Anthropic SDK calls")
    Component(yfinance_svc, "yfinance_service, pricing", "Python", "Yahoo data, FX conversion, prices")
    Component(risk, "risk, proposal, agent_limits", "Python", "Risk checks enforced in code")
    Component(ibkr_svc, "ibkr", "Python, ib_async", "Mode and account checks, orders")
  }

  ContainerDb(db, "SQLite", "", "")

  Rel(market_r, clients, "Uses")
  Rel(portfolio_r, clients, "Uses")
  Rel(agent_r, clients, "Uses")
  Rel(scheduler, agent_r, "Creates proposals")
  Rel(clients, finnhub_svc, "Builds")
  Rel(clients, claude_svc, "Builds")
  Rel(market_r, yfinance_svc, "Uses")
  Rel(portfolio_r, yfinance_svc, "Uses")
  Rel(agent_r, risk, "Checks every order")
  Rel(agent_r, ibkr_svc, "Uses")
  Rel(broker_r, ibkr_svc, "Uses")
  Rel(settings_r, db, "Reads/writes")
  Rel(agent_r, db, "Reads/writes")
```
