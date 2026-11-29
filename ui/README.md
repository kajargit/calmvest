# calmvest-ui

Vue 3 frontend for Calmvest, a personal investment assistant in English and Estonian.

## Stack

- **Vue 3** and **TypeScript** — component-based UI
- **Vite** — dev server and build
- **Axios** — HTTP calls to the API
- **vue-i18n** — translations (Estonian by default, English as an option)

## Translations

- Messages are in `src/i18n/messages/`, one file per topic, with `et` and `en` side by side. `en` must match the
  structure of `et`; a missing translation is a build error.
- Use `t` from `src/i18n` (`import { t } from '../i18n'`): it accepts only existing keys.
- Number and date formats: `intlLocale` (`et-EE` / `en-GB`).
- Longer content (Learn chapters, About view) is in `src/learn.ts`, `src/content/learn.en.ts`, `src/content/about.ts`.
- Server messages (`{code, params}`) are turned into text by `src/serverMessages.ts`.

## Quick start

```bash
cd ui
npm install
npm run dev
```

The app runs at **http://localhost:5180** and expects the API (`api/`) at `http://localhost:8000`.

## Scripts

```bash
npm run dev      # dev server with hot reload
npm run build    # type check + production build (dist/)
npm run preview  # preview the build
```

## Project layout

```
ui/
├── src/
│   ├── main.ts                    # Entry point
│   ├── App.vue                    # Root: views (`view`), stock detail, missing-key banner
│   ├── api.ts                     # All API calls (Axios; `dashboardApi` without the loading overlay)
│   ├── types.ts                   # TypeScript types
│   ├── style.css                  # All styles
│   ├── composables/               # useAuth, useWatchlist, usePortfolioTotals, useLoadingOverlay, useBrokerStatus, useMissingApiKey
│   └── components/
│       ├── AppRail.vue            # Icon rail (navigation, user menu)
│       ├── BrandMark.vue          # Logo mark
│       ├── Icon.vue               # Line icons
│       ├── PasswordInput.vue      # Password field with show/hide
│       ├── DashboardView.vue      # Home (portfolio, agent, market, watchlist, events, news)
│       ├── AgentView.vue          # Agent: connection status, cash, positions, tabs
│       ├── SettingsView.vue       # Settings: API keys, IBKR connection, automation, settings log
│       ├── PortfolioView.vue      # Portfolio (manual + IBKR, currencies, P&L, AI analysis)
│       ├── WatchlistView.vue      # Watchlist
│       ├── WatchlistSidebar.vue   # Compact watchlist next to the stock detail
│       ├── WatchlistFeed.vue      # News feed
│       ├── SectorOverview.vue     # Sectors, sentiment gauge, AI market overview
│       ├── CalendarsView.vue      # Calendars: earnings, dividends, IPOs
│       ├── LearnView.vue          # Learn: six beginner chapters
│       └── ToolsView.vue          # Tools: DCA calculator, stock comparison
├── index.html
├── vite.config.ts
└── tsconfig.json
```

## Features

**Home** — portfolio total, agent status, sentiment gauge, indices, biggest watchlist movers, allocation, upcoming
events and news. Each card loads on its own.

**Agent** — target allocation, purchase proposals, risk limits, kill switch, orders and audit log on an IBKR account
(paper by default; live mode shows a red LIVE badge and asks for the password on every order). The connection is set
up in Settings.

**Settings** — Finnhub and Anthropic API keys (password to change, check button), IBKR connection, automatic
proposals, settings log.

**Watchlist** — add tickers and follow current prices and daily change.

**Stock detail** — company profile, key metrics (P/E, EPS, P/B, margins), dividends, insider transactions,
earnings, price targets, AI analysis card, news with AI summary, explanation of today's move.

**Portfolio** — positions in USD, EUR or GBP with current price, value, cost, P&L and P&L %; precious metals; the
IBKR account; totals with live exchange rates; AI portfolio analysis.

**Market overview** — S&P 500, Nasdaq 100, Dow Jones; 11 sector ETFs; sentiment gauge (VIX + momentum + breadth);
AI market overview.

**Tools** — compare up to 4 stocks; DCA calculator.

**IPO calendar** — upcoming listings with AI descriptions.

## Baltic and Xetra tickers

Ticker format: `TSM1T.TL` (Tallinn), `SAB.RG` (Riga), `TEO1L.VS` (Vilnius), `VWCE.DE` (Xetra).
Enter them by hand in the watchlist or the portfolio form; the symbol search covers US stocks only.
