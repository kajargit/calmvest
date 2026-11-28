# Calmvest

A self-hosted personal investment assistant: stock data, AI analysis, portfolio tracking, a beginner’s investing
guide and an optional investment agent for an Interactive Brokers **paper** account. The UI is in English and
Estonian.

> **Not investment advice.** Calmvest shows general information and AI-generated analysis. It does not give
> personal investment advice and comes without any warranty. The investment agent only works with an Interactive
> Brokers paper (simulated) account; live trading is disabled in the code.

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

- [Docker](https://docs.docker.com/get-docker/) with Docker Compose
- A [Finnhub](https://finnhub.io/register) API key (free tier is enough)
- An [Anthropic](https://console.anthropic.com) API key — **paid**: AI features call the Claude API and you are
  billed by Anthropic for usage
- Optional, for the agent: an Interactive Brokers account with a paper trading account and
  [IB Gateway](https://www.interactivebrokers.com/en/trading/ibgateway-stable.php)

## Quick start

```bash
git clone <repository-url> calmvest
cd calmvest
cp .env.example .env
```

Open `.env` and fill in `FINNHUB_API_KEY` and `ANTHROPIC_API_KEY`. The other values have working defaults.

```bash
docker compose up -d --build
```

Open <http://localhost:3000>. On the first start the page shows **Create your account**: choose a username,
password and language. Calmvest supports **one user per installation**; after the account exists, the page
shows the normal sign-in.

The database is created automatically in `./data/calmvest.db` and updated on every start.

## Configuration

All settings are in `.env` (see `.env.example`). The API refuses to start if a required value is missing or still
contains the `your_...` placeholder, and lists everything that is missing.

| Variable | Required | Default in example | Meaning |
|---|---|---|---|
| `FINNHUB_API_KEY` | yes | — | Market data |
| `ANTHROPIC_API_KEY` | yes | — | AI features (paid) |
| `SESSION_COOKIE_SECURE` | yes | `false` | `true` when served over HTTPS, `false` for `http://localhost` |
| `DATABASE_URL` | yes | `sqlite:///../data/calmvest.db` | Only for local development; Docker Compose uses `/data/calmvest.db` |
| `IB_TRADING_MODE` | yes | `paper` | Only `paper` is allowed |
| `AGENT_SCHEDULER_ENABLED` | yes | `true` | `true`: automatic agent proposal every 7 days while a market is open |
| `AGENT_MAX_TOTAL_EUR` | yes | `10000` | Server cap for the agent’s total budget |
| `AGENT_MAX_MONTHLY_EUR` | yes | `1000` | Server cap for monthly purchases |
| `AGENT_MAX_TRADE_EUR` | yes | `500` | Server cap for a single order |
| `UI_PORT` | no | `3000` | Host port of the web UI |
| `API_PORT` | no | `8090` | Host port of the API |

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
4. **Connect the account to your user** (replace the username and account ID):

   ```bash
   docker compose exec api uv run python manage.py broker-connect <username> \
     --host host.docker.internal --port 4002 --client-id 1 --account DU1234567
   docker compose exec api uv run python manage.py ib-check <username>
   ```

5. In the UI, open **Agent → Limits**, set the limits and release the kill switch, then choose a target allocation
   in **Agent → Strategy**.

Markets: funds as UCITS ETFs on Xetra in EUR (for example `VWCE.DE`) and single US stocks in USD. EU retail
investors cannot buy US-registered ETFs (KID/PRIIPs rule), so the agent blocks them.

## Data, backups and updates

- All data is in `./data/calmvest.db` (SQLite). Back it up by copying the file while the containers are stopped:

  ```bash
  docker compose stop
  cp data/calmvest.db data/calmvest.backup.db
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
| API container exits with `Missing required settings: ...` | Fill in the listed values in `.env`, then `docker compose up -d` |
| Port 3000 or 8090 already in use | Set `UI_PORT` / `API_PORT` in `.env` |
| “Cannot connect to the server” on the sign-in page | Check `docker compose ps` and `docker compose logs api` |
| AI features fail | Check that the Anthropic key is valid and the account has credit |
| Agent: “Broker not connected” | Run `broker-connect` (see above) |
| Agent: “IB Gateway is not responding” | Gateway running and logged in, API settings above, port 4002 |
| Order rejected with a KID message | US ETFs are not available to EU retail investors; use UCITS ETFs |

Logs: `docker compose logs -f api`.

## Development without Docker

Requirements: Python 3.11+ with [uv](https://docs.astral.sh/uv/), Node.js 22+.

```bash
cp .env.example .env            # fill in the keys

cd api
uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env uvicorn main:app --reload      # http://localhost:8000
uv run --env-file ../.env pytest                          # tests

cd ../ui
npm install
npm run dev                                               # http://localhost:5180
npm run build                                             # type check + production build
```

Project layout:

```
api/              FastAPI backend (routers/, services/, alembic/ migrations, tests/)
ui/               Vue 3 + TypeScript frontend (src/components/, src/i18n/ translations)
data/             SQLite database (created on first start, not in git)
```

## Data sources and limitations

- **Finnhub** — US stocks: price, profile, metrics, news, insider transactions, earnings, IPO calendar
- **yfinance** — Baltic (`.TL`, `.RG`, `.VS`) and Xetra (`.DE`) tickers, analyst targets, sector ETFs, Fear & Greed
- **Claude (Anthropic)** — all AI features
- No price charts (Finnhub free tier), prices delayed by ~15 minutes, limited data for Baltic stocks

---

## Eesti keeles

Calmvest on isehostitav investeerimisabi: aktsiaandmed, AI analüüs, portfell, algaja investori õpik ja valikuline
investeerimisagent Interactive Brokersi **paper**-kontole. Kasutajaliides on eesti ja inglise keeles.
See ei ole investeerimisnõu.

**Kiire algus**

1. `git clone <repository-url> calmvest && cd calmvest`
2. `cp .env.example .env` ja täida `FINNHUB_API_KEY` (tasuta) ning `ANTHROPIC_API_KEY` (tasuline)
3. `docker compose up -d --build`
4. Ava <http://localhost:3000> ja loo konto. Paigalduse kohta on üks kasutaja.

Agendi seadistus (IB Gateway: **IB API**, Paper Trading, Read-Only API maha, port 4002, `broker-connect`) on
kirjas ülal jaotises *Investment agent*. Seadistuste tabel on jaotises *Configuration*.
