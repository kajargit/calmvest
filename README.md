# Calmvest

A self-hosted personal investment assistant: stock data, AI analysis, portfolio tracking, a beginner’s investing
guide and an optional investment agent for an Interactive Brokers account (**paper** by default). The UI is in
English and Estonian.

> **Disclaimer.** Calmvest is a personal hobby project and a tool for your own research, not a financial service.
> The author is not a licensed financial adviser, and nothing in the app or this repository is investment, tax or
> legal advice. Market data can be delayed or wrong, and AI-generated text can be inaccurate or incomplete. You alone
> are responsible for your investment decisions and for any order you confirm, including orders proposed by the
> investment agent. The software is provided "as is", without warranty of any kind; the author is not liable for any
> losses or damages arising from its use (see sections 15–16 of the [license](LICENSE)). Investing involves risk,
> including the loss of capital. The investment agent uses an Interactive Brokers paper (simulated) account by
> default; live trading with real money only runs when you set `IB_TRADING_MODE=live` yourself.

![Calmvest dashboard](docs/screenshot.png)

## Features

- **Dashboard** — portfolio total, agent status, market sentiment, indices, watchlist movers, upcoming events, news
- **Stocks** — US, Baltic and Xetra tickers: price, company profile, key metrics, analyst targets, earnings,
  dividends, insider transactions, news
- **AI** — analysis card, news summary with sentiment, “Why is it moving?”, metric explanations, portfolio
  analysis, market overview, IPO descriptions (answers in your language)
- **Portfolio** — stocks and precious metals with profit/loss in EUR, USD or GBP, plus the IBKR account
- **Tools** — DCA calculator, side-by-side stock comparison
- **Calendars** — earnings, dividends, IPOs
- **Learn** — six chapters on investing basics for beginners
- **Agent (optional)** — target allocation, purchase proposals, risk limits enforced in code, kill switch, audit
  log; every order needs your confirmation

## Requirements

- [Docker](https://docs.docker.com/get-docker/) with Docker Compose 2.24 or newer
- A [Finnhub](https://finnhub.io/register) API key (free tier is enough) for US stock data
- An [Anthropic](https://console.anthropic.com) API key — **paid**: AI features call the Claude API and you are
  billed by Anthropic for usage

Both keys are entered in the app (**Settings**), not in a file. Baltic and Xetra tickers work without a Finnhub key.
- Optional, for the agent: an Interactive Brokers account (a paper trading account to start with) and
  [IB Gateway](https://www.interactivebrokers.com/en/trading/ibgateway-stable.php)

## Quick start

```bash
git clone <repository-url> calmvest
cd calmvest
docker compose up -d --build
```

No `.env` file is needed: Docker Compose has defaults for every server setting (see *Configuration*).

1. Open <http://localhost:3000>. On the first start the page shows **Create your account**: choose a username,
   password and language. Calmvest supports **one user per installation**; after the account exists, the page
   shows the normal sign-in.
2. After the account is created, **Settings** opens. Under **API keys**, add the Finnhub and Anthropic keys
   (**Add key…**, confirm with your password). Each key is checked right after saving.
3. Optional: set up the investment agent (see *Investment agent*).

The database is created automatically in `./data/calmvest.db` and updated on every start. If a feature needs a key
that is missing, a notice with **Open Settings** appears at the top of the page.

## Configuration

**In the app (Settings):** Finnhub and Anthropic API keys, the IBKR connection and automatic agent proposals.
They belong to your user and are stored in the database. Saving a key or the IBKR connection asks for your
password, and every change is recorded in the settings log. After saving, a key is never shown again, only its last
four characters.

> The keys are stored in `./data/calmvest.db` as plain text. Treat the database file and its backups like a
> password file.

**Server settings (`.env`):** only limits that must not be changeable from the browser. With Docker Compose the
file is optional; create it from `.env.example` only to change a default. For development without Docker every
value is required: the API refuses to start and lists everything that is missing.

| Variable | Docker default | Meaning |
|---|---|---|
| `SESSION_COOKIE_SECURE` | `false` | `true` when served over HTTPS, `false` for `http://localhost` |
| `IB_TRADING_MODE` | `paper` | `paper` (simulated, `DU…` accounts) or `live` (real money, live accounts only) |
| `AGENT_MAX_TOTAL_EUR` | `10000` | Server cap for the agent’s total budget |
| `AGENT_MAX_MONTHLY_EUR` | `1000` | Server cap for monthly purchases |
| `AGENT_MAX_TRADE_EUR` | `500` | Server cap for a single order |
| `UI_PORT` | `3000` | Host port of the web UI |
| `API_PORT` | `8090` | Host port of the API |
| `DATABASE_URL` | set by Compose | Only for development without Docker: `sqlite:///../data/calmvest.db` |

The agent limits you set in the UI can never exceed these caps.

## Investment agent (optional)

The agent connects to your own IB Gateway. It proposes purchases according to your target allocation and limits;
nothing is sent to IBKR until you press **Confirm and send order**.

1. **Paper account.** In IBKR Client Portal: Settings → Account Settings → Paper Trading Account. The paper
   account ID starts with `DU`.
2. **IB Gateway.** Start IB Gateway, choose **IB API** (not FIX CTCI) and **Paper Trading**, log in with the paper
   account.
3. **Gateway API settings** (Configure → Settings → API → Settings):
   - **Read-Only API** must be off, otherwise orders cannot be sent
   - Socket port **4002** (paper default)
   - Connections from Docker do not come from localhost: if the agent reports that IB Gateway is not responding,
     add the Docker host address to **Trusted IPs** or turn off **Allow connections from localhost only**
4. **Connect IBKR** in **Settings → IBKR connection**: host `host.docker.internal` (Docker) or `127.0.0.1`
   (development without Docker), port `4002`, client ID `1`, your `DU…` account ID. **Save and check** asks for
   your password and then tests the connection; the status shows *Connected*, *Not responding* or *Wrong account*.
5. Open **Agent → Limits**, set the limits and release the kill switch, then choose a target allocation in
   **Agent → Strategy**. **Stop agent** at the top of the Agent view turns the kill switch on at any time.
6. Optional: turn on **Settings → Automatic proposals**. The agent then makes a proposal every 7 days while a
   market is open. It is off by default, and every order still needs your confirmation.

**Live trading (real money).** Start with paper and switch only when you trust the setup:

1. Set `IB_TRADING_MODE=live` in `.env` and restart (`docker compose up -d`).
2. Log in to IB Gateway with **Live Trading**; the default socket port is **4001**.
3. In **Settings → IBKR connection** save your live account ID (starts with `U`) and port `4001`.

The mode and the account must match: paper mode accepts only `DU…` accounts, live mode only live accounts, and
the agent refuses to connect otherwise. In live mode the badge shows **LIVE · REAL MONEY**, and confirming an order
asks for your password. Limits, the kill switch and the server caps work the same way in both modes.

Markets: funds as UCITS ETFs on Xetra in EUR (for example `VWCE.DE`) and single US stocks in USD. EU retail
investors cannot buy US-registered ETFs (KID/PRIIPs rule), so the agent blocks them.

## Data, backups and updates

- All data is in `./data/calmvest.db` (SQLite), including your API keys. Back it up by copying the file. Stop the
  containers first, so the copy is not taken in the middle of a write:

  ```bash
  docker compose stop
  cp data/calmvest.db data/calmvest.backup.db      # Windows cmd: copy data\calmvest.db data\calmvest.backup.db
  docker compose start
  ```

- Update to a new version:

  ```bash
  git pull
  docker compose up -d --build
  ```

  Database migrations run automatically on start.

## Troubleshooting

| Symptom | Fix |
|---|---|
| API exits with `Missing required settings: ...` (without Docker) | Fill in the listed values in `.env` |
| `docker compose` rejects `env_file` / `required` | Update Docker Compose to 2.24 or newer |
| Port 3000 or 8090 already in use | Set `UI_PORT` / `API_PORT` in `.env` |
| “Cannot connect to the server” on the sign-in page | Check `docker compose ps` and `docker compose logs api` |
| Notice “… API key is missing” | **Open Settings** and add the key |
| “Anthropic rejected the key” / AI features fail | **Check** the key in Settings; the Anthropic account needs credit |
| Agent: “Broker not connected” | **Settings → IBKR connection** (see *Investment agent*) |
| Agent: “IB Gateway is not responding” | Gateway running and logged in, API settings above, port 4002 |
| Order rejected with a KID message | US ETFs are not available to EU retail investors; use UCITS ETFs |

Logs: `docker compose logs -f api`.

## Development without Docker

Requirements: Python 3.11+ with [uv](https://docs.astral.sh/uv/), Node.js 22+.

```bash
cp .env.example .env            # Windows cmd: copy .env.example .env

cd api
uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env uvicorn main:app --reload      # http://localhost:8000
uv run pytest                                             # tests (no .env needed)

cd ../ui
npm install
npm run dev                                               # http://localhost:5180
npm run build                                             # type check + production build
```

API keys are added in the app (Settings), as with Docker. In **Settings → IBKR connection** use host `127.0.0.1`.

Command line tools for diagnostics (in `api/`; with Docker run them as `docker compose exec api uv run python manage.py ...`):

```bash
uv run --env-file ../.env python manage.py create-user <username>    # alternative to the setup page
uv run --env-file ../.env python manage.py ib-check <username>       # test the IBKR connection, read only
uv run --env-file ../.env python manage.py broker-connect <username> --host 127.0.0.1 --port 4002 --client-id 1 --account DU1234567
```

Project layout:

```
api/              FastAPI backend (routers/, services/, alembic/ migrations, tests/)
ui/               Vue 3 + TypeScript frontend (src/components/, src/i18n/ translations)
data/             SQLite database (created on first start, not in git)
```

## Data sources and limitations

| Source | Used for | Key |
|---|---|---|
| [Finnhub](https://finnhub.io) | US stocks: price, profile, metrics, news, insider transactions, earnings, IPO calendar, analyst recommendations | your own (free tier) |
| [yfinance](https://github.com/ranaroussi/yfinance) (Yahoo Finance data) | Baltic (`.TL`, `.RG`, `.VS`) and Xetra (`.DE`) tickers, analyst price targets, sector ETFs, exchange rates, gold and silver prices, VIX and S&P 500 for the sentiment gauge | none |
| [Google News](https://news.google.com) RSS | Additional news headlines for Baltic and Xetra tickers | none |
| [Claude](https://www.anthropic.com/claude) by Anthropic | All AI features (see below) | your own (paid) |
| [Interactive Brokers](https://www.interactivebrokers.com) via IB Gateway | Agent: account, positions, contract details, orders | your own paper (or live) account |

AI models (Claude API):

| Feature | Model | Effort |
|---|---|---|
| News summary, metric and IPO explanations, “Why is it moving?”, market overview | Claude Haiku 5.5 | low |
| Stock analysis card, portfolio analysis | Claude Sonnet 5.5 | medium |
| Agent: AI target allocation (with optional web search) | Claude Opus 5.5 | medium / high |

The AI target allocation is the most expensive call; the other features cost a fraction of a cent to a few cents
per request. Check current prices on [anthropic.com/pricing](https://www.anthropic.com/pricing).

Limitations:

- The **sentiment gauge** (“Fear & Greed”) is calculated by Calmvest from VIX (40 %), the S&P 500 against its
  50-day average (35 %) and how many sector ETFs are up (25 %); it is not the CNN Fear & Greed Index.
- yfinance is an unofficial library for Yahoo Finance data and can break when Yahoo changes its site.
- No price charts (Finnhub free tier), prices delayed by ~15 minutes, limited data for Baltic stocks.

## Third-party services

Calmvest is an independent project and is not affiliated with, endorsed by or sponsored by Finnhub, Yahoo, Google,
Anthropic or Interactive Brokers. Their names are used only to describe which services the app connects to. You are
responsible for following the terms of each service you use with your own keys and accounts; Yahoo Finance data via
yfinance is intended for personal use.

## License

Calmvest is licensed under the [GNU Affero General Public License v3.0](LICENSE). If you run a modified version as a
network service for others, you must make your source code available to its users.

---

## Eesti keeles

Calmvest on isehostitav investeerimisabi: aktsiaandmed, AI analüüs, portfell, algaja investori õpik ja valikuline
investeerimisagent Interactive Brokersi kontole (vaikimisi **paper**). Kasutajaliides on eesti ja inglise keeles.

> **Lahtiütlus.** Calmvest on isiklik hobiprojekt ja abivahend, mitte finantsteenus. Autor ei ole
> investeerimisnõustaja ning rakendus ei anna investeerimis-, maksu- ega õigusnõu. Andmed võivad olla hilinenud või
> vigased. AI vastused ei pruugi olla 100% õiged: need võivad sisaldada vigu, puudusi või väljamõeldud fakte, nii et
> kontrolli olulist infot ise. Investeerimisotsuste ja kinnitatud orderite eest vastutad sina. Tarkvara antakse
> „nagu on“, ilma garantiita; autor ei vastuta kasutamisest tekkinud kahju eest. Investeerimisega kaasneb risk,
> sh raha kaotamise risk.

Litsents: GNU AGPL v3.0 (`LICENSE`). Projekt ei ole seotud Finnhubi, Yahoo, Google'i, Anthropicu ega
Interactive Brokersiga.

**Kiire algus**

1. `git clone <repository-url> calmvest && cd calmvest`
2. `docker compose up -d --build` (`.env` faili pole vaja)
3. Ava <http://localhost:3000> ja loo konto. Paigalduse kohta on üks kasutaja.
4. Avaneb **Seaded**: lisa Finnhubi (tasuta) ja Anthropicu (tasuline) API võti. Võtmed hoitakse andmebaasis.

Agendi jaoks seadista IB Gateway (**IB API**, Paper Trading, Read-Only API maha, port 4002) ja ühenda konto
vaates **Seaded → IBKR ühendus**. Täpsemalt jaotises *Investment agent*, serveri seaded jaotises *Configuration*.

Päris rahaga kauplemiseks pane `.env` faili `IB_TRADING_MODE=live`, logi Gatewaysse sisse **Live Trading** valikuga
(port 4001) ja salvesta seadetes päris konto ID (algab `U`-ga). Režiim ja konto peavad klappima. Live-režiimis näitab
märk **LIVE · PÄRIS RAHA** ja orderi kinnitamine küsib parooli. Kasuta omal vastutusel.
