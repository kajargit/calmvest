# calmvest-api

FastAPI backend Calmvest rakendusele. Pakub REST API-t aktsiahindade, portfelli, jälgimisloendi ja AI analüüsi jaoks.

## Tehnoloogiad

- **Python 3.11+** + **FastAPI** — REST API
- **uv** — pakettide haldus ja virtuaalkeskkond
- **Finnhub** — USA aktsiate andmed (hinnad, profiil, näitajad, uudised, insider, earnings, IPO)
- **yfinance** — Balti aktsiad (.TL/.RG/.VS), hinnasihid, ETF-id, Fear & Greed
- **Anthropic Claude** — AI analüüs ja selgitused eesti keeles

## Kiire alustamine

```bash
# Klooni repo ja liigu kausta
cd api

# Installi sõltuvused
uv sync

# Kopeeri ja täida keskkonnamuutujad
cp .env.example .env

# Käivita arendusserver
uv run uvicorn main:app --reload
```

API töötab aadressil **http://localhost:8000**  
Interaktiivne dokumentatsioon: **http://localhost:8000/docs**

## Keskkonnamuutujad

Loo `.env` fail järgmiste muutujatega:

```env
FINNHUB_API_KEY=your_finnhub_key      # finnhub.io tasuta API võti
ANTHROPIC_API_KEY=your_anthropic_key  # Anthropic API võti
DATABASE_URL=sqlite:///../data/calmvest.db  # andmebaas (SQLAlchemy URL)
SESSION_COOKIE_SECURE=false           # true HTTPS-i taga, false HTTP-ga (kohustuslik)
IB_TRADING_MODE=paper                 # IBKR režiim, praegu lubatud ainult paper (kohustuslik brokeri jaoks)
AGENT_SCHEDULER_ENABLED=true          # automaatne ettepanek (7 päeva viimasest, turu lahtiolekul); true/false, kohustuslik
AGENT_MAX_TOTAL_EUR=10000             # agendi eelarve ülempiir (UI-s ei saa üle seada)
AGENT_MAX_MONTHLY_EUR=1000            # agendi kuu ostude ülempiir
AGENT_MAX_TRADE_EUR=500               # agendi ühe tehingu ülempiir
```

Käivita `.env`-iga: `uv run --env-file ../.env uvicorn main:app --reload`

## Kasutajad

Registreerimislehte pole, kasutajad luuakse käsurealt:

```bash
uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env python manage.py create-user <kasutaja>
uv run --env-file ../.env python manage.py import-json <kasutaja> ../data   # vanade JSON-failide ühekordne import
```

Kõik endpointid peale `/`, `/auth/login`, `/auth/logout` ja `/auth/setup` nõuavad sisselogimist (HttpOnly küpsis).
`/auth/setup` loob esimese ja ainsa kasutaja ainult tühja andmebaasi korral (üks kasutaja paigalduse kohta).

Kasutaja keel (`et` või `en`) on `users.language` väljal; `GET /auth/me` tagastab selle ja `PUT /auth/me/language`
muudab seda. AI vastused (analüüs, uudiste kokkuvõte, turuülevaade, AI soovitus) tulevad kasutaja keeles.
Kasutajale nähtavad vead tulevad kujul `{"detail": {"code": "...", "params": {...}}}`; teksti koostab UI.

## Broker (Interactive Brokers)

Iga kasutaja kasutab oma IB Gateway't (Read-Only API, paper port 4002). Ühendus seotakse kasutajaga
andmebaasis; Gateway peab tagastama täpselt seotud konto, lubatud on ainult paper-kontod (`DU...`).

```bash
uv run --env-file ../.env python manage.py broker-connect <kasutaja> --host 127.0.0.1 --port 4002 --client-id 1 --account DU1234567
uv run --env-file ../.env python manage.py ib-check <kasutaja>
```

## API endpointid

### Aktsiad
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/search?q={query}` | Aktsiate otsing (ainult USA) |
| GET | `/stocks/{ticker}/quote` | Hetke hind |
| GET | `/stocks/{ticker}/profile` | Ettevõtte profiil |
| GET | `/stocks/{ticker}/metrics` | Põhinäitajad (P/E, EPS, P/B jne) |
| GET | `/stocks/{ticker}/dividends` | Dividendide ajalugu |
| GET | `/stocks/{ticker}/insider` | Insaider tehingud |
| GET | `/stocks/{ticker}/earnings` | Tulemuste kalender |
| GET | `/stocks/{ticker}/price-target` | Analüütikute hinnasihid |
| GET | `/stocks/{ticker}/movement` | AI selgitus päeva hinnaliikumisele |
| GET | `/stocks/{ticker}/explain-metric` | AI selgitus näitajale |

### Analüüs
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/analysis/{ticker}` | AI põhjalik aktsia analüüsikaart |

### Uudised
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/news/{ticker}` | Aktsia uudised AI kokkuvõttega |
| GET | `/news/general` | Üldised turuuudised |

### Portfell
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/portfolio` | Kõik positsioonid hetke hindadega |
| POST | `/portfolio` | Lisa või uuenda positsioon |
| DELETE | `/portfolio/{ticker}` | Kustuta positsioon |
| GET | `/portfolio/analyze` | AI portfelli analüüs |
| GET | `/portfolio/forex` | Hetke EURUSD kurss |

### Broker
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/broker/account` | IBKR konto raha ja positsioonid (404 ühendamata, 503 Gateway ei vasta, 409 vale konto) |

### Agent
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/agent/settings` | Agendi limiidid, hädapidur ja serveri ülempiirid |
| PUT | `/agent/settings` | Muuda limiite (tõstmine nõuab parooli; üle `.env` ülempiiri → 422) |
| POST | `/agent/kill-switch` | Hädapidur sisse (alati) / välja (nõuab parooli) |
| GET | `/agent/strategy` | Sihtjaotus (USA aktsiad `AAPL`, Xetra `VWCE.DE`; kokku 100 %) ja summa korraga |
| PUT | `/agent/strategy` | Muuda strateegiat (summa ≤ kehtiv tehingu maksimum; vigane → 422) |
| POST | `/agent/strategy/suggestions` | AI sihtjaotuse soovitus (Claude Opus 5.5 → IBKR kontroll → Finnhubi taust → valikuline veebiotsing → jaotus) |
| GET | `/agent/strategy/suggestions/latest` | Viimane AI soovitus |
| POST | `/agent/strategy/suggestions/{id}/apply` | Võta AI soovitus kasutusse (asendab sihtjaotuse) |
| POST | `/agent/strategy/suggestions/{id}/discard` | Loobu AI soovitusest |
| GET | `/agent/proposals` | Oma ettepanekud, uusimad ees (ootel üle 24 h → aegunud) |
| POST | `/agent/proposals/run` | Tee ettepanek kohe (vajab Gateway't; ootel ettepanek olemas → 409) |
| POST | `/agent/proposals/{id}/reject` | Lükka ootel ettepanek tagasi |
| POST | `/agent/proposals/{id}/confirm` | Kinnita: turg lahti (Finnhub), värske hind, risk uuesti → päevane limit-order paper-kontole |
| GET | `/agent/orders` | Oma orderid, uusimad ees |
| POST | `/agent/orders/refresh` | Uuenda orderite olekut IBKR-ist |
| GET | `/agent/audit` | Oma audit-logi, uusimad ees |

### Jälgimisloend
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/watchlist` | Jälgimisloend hindadega |
| POST | `/watchlist` | Lisa ticker |
| DELETE | `/watchlist/{ticker}` | Eemalda ticker |

### Turg
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/market/indices` | Peamised indeksid (S&P 500, Nasdaq, Dow) |
| GET | `/market/sectors` | Sektoriülevaade (ETF-ide põhjal) |
| GET | `/market/fear-greed` | Fear & Greed indeks |
| GET | `/market/overview` | AI turuülevaade |

### IPO
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/ipo/calendar` | IPO kalender (järgmised 90 päeva) |
| GET | `/ipo/describe` | AI IPO kirjeldus |

## Projekti struktuur

```
api/
├── main.py                 # FastAPI rakendus, CORS, globaalsed endpointid
├── models.py               # Pydantic andmemudelid
├── routers/
│   ├── stocks.py           # Aktsia endpointid
│   ├── portfolio.py        # Portfelli CRUD ja analüüs
│   ├── watchlist.py        # Jälgimisloendi CRUD
│   ├── market.py           # Turu ülevaade
│   ├── news.py             # Uudised
│   └── analysis.py         # AI analüüsikaart
└── services/
    ├── finnhub_service.py  # Finnhub API (USA aktsiad)
    ├── yfinance_service.py # yfinance (Balti aktsiad, ETF-id, forex)
    └── claude_service.py   # Anthropic Claude AI
```

## Andmesalvestus

Andmed on SQLite andmebaasis (`DATABASE_URL`), skeemi haldab Alembic (`alembic/versions/`).
Tabelid: `users`, `sessions`, `watchlist`, `portfolio`, `metals` — andmetabelid on kasutajapõhised (`user_id`).

## Balti aktsiad

Tickeri formaat: `TSM1T.TL` (Tallinn), `SAB.RG` (Riia), `TEO1L.VS` (Vilnius).

Balti tickereid (`.TL`, `.RG`, `.VS`) ja Xetra tickereid (`.DE`, EUR) tuvastab laiend — need suunatakse automaatselt yfinance teenusesse. USA aktsiate automaatne otsing Balti tickereid ei toeta.

## Piirangud

- Hinnagraafik puudub — Finnhub blokeerib tasuta tieris `/stock/candle` endpointi
- Balti aktsiate earnings, insider ja hinnasihid puuduvad (yfinance ei paku)
- Hinnad on ~15 min viitajaga (tasuta API)
