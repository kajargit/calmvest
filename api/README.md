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

# Kopeeri serveri seaded (juurkaustas; Windows cmd: copy ..\.env.example ..\.env)
cp ../.env.example ../.env

# Andmebaas ja arendusserver
uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env uvicorn main:app --reload
```

API töötab aadressil **http://localhost:8000**  
Interaktiivne dokumentatsioon: **http://localhost:8000/docs**

## Keskkonnamuutujad

`.env` sisaldab ainult serveri seadeid (kõik kohustuslikud, puudumisel käivitus kukub ja loetleb puuduvad):

```env
DATABASE_URL=sqlite:///../data/calmvest.db  # andmebaas (SQLAlchemy URL)
SESSION_COOKIE_SECURE=false           # true HTTPS-i taga, false HTTP-ga
IB_TRADING_MODE=paper                 # IBKR režiim, lubatud ainult paper
AGENT_MAX_TOTAL_EUR=10000             # agendi eelarve ülempiir (UI-s ei saa üle seada)
AGENT_MAX_MONTHLY_EUR=1000            # agendi kuu ostude ülempiir
AGENT_MAX_TRADE_EUR=500               # agendi ühe tehingu ülempiir
```

Finnhubi ja Anthropicu API võtmed on kasutaja seaded andmebaasis (`user_api_keys`), mitte `.env`-is.
Puuduva võtme korral vastab võtit vajav endpoint `409 {"code": "api_key_missing", "params": {"provider": ...}}`.

## Kasutajad

Esimene ja ainus konto luuakse avalehel (`/auth/setup`). Käsurealt on alternatiiv:

```bash
uv run --env-file ../.env python manage.py create-user <kasutaja>
```

Kõik endpointid peale `/`, `/auth/login`, `/auth/logout` ja `/auth/setup` nõuavad sisselogimist (HttpOnly küpsis).
`/auth/setup` loob esimese ja ainsa kasutaja ainult tühja andmebaasi korral (üks kasutaja paigalduse kohta).

Kasutaja keel (`et` või `en`) on `users.language` väljal; `GET /auth/me` tagastab selle ja `PUT /auth/me/language`
muudab seda. AI vastused (analüüs, uudiste kokkuvõte, turuülevaade, AI soovitus) tulevad kasutaja keeles.
Kasutajale nähtavad vead tulevad kujul `{"detail": {"code": "...", "params": {...}}}`; teksti koostab UI.

## Broker (Interactive Brokers)

Kasutaja ühendab oma IB Gateway UI-s (Seaded → IBKR ühendus, `PUT /broker/connection`, parooliga). Gateway peab
tagastama täpselt seotud konto, lubatud on ainult paper-kontod (`DU...`). Diagnoosiks käsurealt:

```bash
uv run --env-file ../.env python manage.py ib-check <kasutaja>
uv run --env-file ../.env python manage.py broker-connect <kasutaja> --host 127.0.0.1 --port 4002 --client-id 1 --account DU1234567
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
| GET | `/broker/mode` | Serveri kauplemisrežiim (`paper`) |
| GET | `/broker/connection` | Oma IBKR ühendus (404 ühendamata) |
| PUT | `/broker/connection` | Salvesta ühendus (parool, ainult `DU...` konto; logisse) |

### Seaded
| Meetod | URL | Kirjeldus |
|--------|-----|-----------|
| GET | `/settings/api-keys` | Finnhubi ja Anthropicu võtme olek (seadistatud, viimased 4 märki, aeg); võtit ei tagastata |
| PUT | `/settings/api-keys/{provider}` | Salvesta võti (parool; logisse viimased 4 märki) |
| POST | `/settings/api-keys/{provider}/check` | Proovipäring salvestatud võtmega (204; 404 puudub, 422 vale, 503 ei vasta) |
| GET | `/settings/agent` | Automaatsed ettepanekud sees/väljas |
| PUT | `/settings/agent` | Muuda automaatseid ettepanekuid (logisse) |
| GET | `/settings/audit` | Seadete logi, uusimad ees |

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
│   ├── analysis.py         # AI analüüsikaart
│   ├── broker.py           # IBKR ühendus ja konto
│   ├── settings.py         # API võtmed, automaatika, seadete logi, ProviderClients sõltuvus
│   └── agent*.py           # Agent: limiidid, strateegia, ettepanekud, orderid, AI soovitus
└── services/
    ├── api_keys.py         # Kasutaja võtmetega kliendid (ProviderClients), võtme kontroll
    ├── finnhub_service.py  # FinnhubService (USA aktsiad)
    ├── yfinance_service.py # yfinance (Balti aktsiad, ETF-id, forex)
    └── claude_service.py   # ClaudeService (Anthropic Claude AI)
```

## Andmesalvestus

Andmed on SQLite andmebaasis (`DATABASE_URL`), skeemi haldab Alembic (`alembic/versions/`).
Tabelid: `users`, `sessions`, `watchlist`, `portfolio`, `metals`, `user_api_keys`, `broker_connections`,
`settings_audit_log`, `agent_*` — andmetabelid on kasutajapõhised (`user_id`). API võtmed on lihttekstina.

## Balti aktsiad

Tickeri formaat: `TSM1T.TL` (Tallinn), `SAB.RG` (Riia), `TEO1L.VS` (Vilnius).

Balti tickereid (`.TL`, `.RG`, `.VS`) ja Xetra tickereid (`.DE`, EUR) tuvastab laiend — need suunatakse automaatselt yfinance teenusesse. USA aktsiate automaatne otsing Balti tickereid ei toeta.

## Piirangud

- Hinnagraafik puudub — Finnhub blokeerib tasuta tieris `/stock/candle` endpointi
- Balti aktsiate earnings, insider ja hinnasihid puuduvad (yfinance ei paku)
- Hinnad on ~15 min viitajaga (tasuta API)
