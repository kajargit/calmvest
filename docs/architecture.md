# Calmvest — Arhitektuuridiagrammid

## C1 — Kontekstidiagramm

```mermaid
C4Context
  title System Context — Calmvest

  Person(investor, "Investor", "Erakasutaja, kes jälgib aktsiaid ja portfelli")

  System(calmvest, "Calmvest", "Isiklik investeerimisabi rakendus eesti keeles")

  System_Ext(finnhub, "Finnhub API", "USA aktsiad: hind, profiil, uudised, insider, earnings, IPO")
  System_Ext(yfinance, "Yahoo Finance", "Balti aktsiad, sektori ETF-id, Fear & Greed indeks")
  System_Ext(claude, "Claude AI (Anthropic)", "AI analüüs ja selgitused eesti keeles")

  Rel(investor, calmvest, "Kasutab", "HTTPS/veebibrauser")
  Rel(calmvest, finnhub, "Pärib andmeid", "REST/JSON")
  Rel(calmvest, yfinance, "Pärib andmeid", "Python lib")
  Rel(calmvest, claude, "Saadab analüüsipäringuid", "REST/JSON")
```

## C2 — Konteinerdiagramm

```mermaid
C4Container
  title Container Diagram — Calmvest

  Person(investor, "Investor", "")

  System_Boundary(sys, "Calmvest") {
    Container(ui, "Vue 3 SPA", "Vue 3, TypeScript, Vite", "Kasutajaliides: otsing, portfell, jälgimisnimekiri, kalender, analüüs")
    Container(api, "FastAPI Backend", "Python, FastAPI, uv", "REST API: aktsiaandmed, analüüs, portfelli haldus")
    ContainerDb(data, "SQLite andmebaas", "SQLite, SQLAlchemy, Alembic", "kasutajad, sessioonid, watchlist, portfell, metallid")
  }

  System_Ext(finnhub, "Finnhub API", "USA aktsiaandmed")
  System_Ext(yfinance, "Yahoo Finance", "Balti aktsiad, ETF-id")
  System_Ext(claude, "Claude AI", "Haiku: kiired selgitused\nSonnet: süvaanalüüs")

  Rel(investor, ui, "Kasutab", "HTTPS")
  Rel(ui, api, "Kutsub", "REST/JSON")
  Rel(api, data, "Loeb/kirjutab", "SQL")
  Rel(api, finnhub, "Pärib", "REST/JSON")
  Rel(api, yfinance, "Pärib", "Python lib")
  Rel(api, claude, "Saadab päringuid", "REST/JSON")
```

## C3 — Komponendidiagramm (FastAPI Backend)

```mermaid
C4Component
  title Component Diagram — FastAPI Backend

  Container_Boundary(api, "FastAPI Backend") {
    Component(stocks_r, "stocks router", "FastAPI", "Aktsia hind, profiil, näitajad, dividend, insider")
    Component(news_r, "news router", "FastAPI", "Uudised + AI kokkuvõtted")
    Component(analysis_r, "analysis router", "FastAPI", "AI tehniline analüüs")
    Component(portfolio_r, "portfolio router", "FastAPI", "Portfelli CRUD, tootlus")
    Component(watchlist_r, "watchlist router", "FastAPI", "Jälgimisnimekirja CRUD")
    Component(market_r, "market router", "FastAPI", "Sektor ETF-id, Fear & Greed, earnings/div kalender")
    Component(metals_r, "metals router", "FastAPI", "Kullahind ja muud metallid")

    Component(finnhub_svc, "finnhub_service", "Python", "Finnhub REST API wrapper")
    Component(yfinance_svc, "yfinance_service", "Python", "yfinance lib wrapper")
    Component(claude_svc, "claude_service", "Python", "Anthropic SDK — Haiku & Sonnet")
  }

  ContainerDb(data, "JSON-failid", "Failisüsteem", "")
  System_Ext(finnhub, "Finnhub API", "")
  System_Ext(yfinance, "Yahoo Finance", "")
  System_Ext(claude, "Claude AI", "")

  Rel(stocks_r, finnhub_svc, "Kasutab")
  Rel(stocks_r, yfinance_svc, "Kasutab")
  Rel(news_r, finnhub_svc, "Kasutab")
  Rel(news_r, claude_svc, "Kasutab")
  Rel(analysis_r, finnhub_svc, "Kasutab")
  Rel(analysis_r, yfinance_svc, "Kasutab")
  Rel(analysis_r, claude_svc, "Kasutab")
  Rel(market_r, yfinance_svc, "Kasutab")
  Rel(portfolio_r, data, "Loeb/kirjutab")
  Rel(watchlist_r, data, "Loeb/kirjutab")
  Rel(finnhub_svc, finnhub, "Kutsub", "REST")
  Rel(yfinance_svc, yfinance, "Kutsub", "Python lib")
  Rel(claude_svc, claude, "Kutsub", "REST")
```
