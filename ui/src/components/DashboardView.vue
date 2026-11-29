<script setup lang="ts">
import { ref, computed, onMounted, type Ref } from 'vue'
import axios from 'axios'
import Icon from './Icon.vue'
import TradingModeBadge from './TradingModeBadge.vue'
import type { AppView, BrokerAccount, Dividend, EarningsEvent, FearGreed, ForexRates, MarketIndex, MetalPosition, PortfolioPosition, StockQuote, WatchlistNewsItem } from '../types'
import { dashboardApi } from '../api'
import { currentUser } from '../composables/useAuth'
import { convertCurrency, totals, addTotals, pnlOf, pnlPctOf, missingNote, accountTotals } from '../composables/usePortfolioTotals'
import { t, fmtDate, fmtNumber as formatNumber, intlLocale } from '../i18n'
import { fearGreedLevel } from '../fearGreed'


const emit = defineEmits<{ select: [view: AppView]; openTicker: [ticker: string] }>()

const CURRENCY = 'EUR'
const EVENT_DAYS = 14
const NEWS_COUNT = 4
const ALLOCATION_ROWS = 6

function useCard<T>(fetcher: () => Promise<T>) {
  const data = ref(null) as Ref<T | null>
  const loading = ref(true)
  const status = ref<number | null>(null)
  const failed = ref(false)
  async function load() {
    loading.value = true
    failed.value = false
    status.value = null
    try {
      data.value = await fetcher()
    } catch (e) {
      data.value = null
      failed.value = true
      status.value = axios.isAxiosError(e) ? e.response?.status ?? null : null
    } finally {
      loading.value = false
    }
  }
  return { data, loading, status, failed, load }
}

type PortfolioData = { positions: PortfolioPosition[]; metals: MetalPosition[]; forex: ForexRates }
type EventsData = { earnings: EarningsEvent[]; dividends: Dividend[] }

const portfolio = useCard<PortfolioData>(async () => {
  const [positions, metals, forex] = await Promise.all([dashboardApi.portfolio(), dashboardApi.metals(), dashboardApi.forex()])
  return { positions, metals, forex }
})
const agent = useCard<BrokerAccount>(dashboardApi.brokerAccount)
const fearGreed = useCard<FearGreed>(dashboardApi.fearGreed)
const indices = useCard<MarketIndex[]>(dashboardApi.indices)
const watchlist = useCard<StockQuote[]>(dashboardApi.watchlist)
const events = useCard<EventsData>(async () => {
  const [earnings, dividends] = await Promise.all([dashboardApi.earnings(), dashboardApi.dividends()])
  return { earnings, dividends }
})
const news = useCard<WatchlistNewsItem[]>(dashboardApi.news)
const loadedAt = ref<Date | null>(null)

const portfolioTotals = computed(() => {
  const d = portfolio.data.value
  if (!d) return null
  const manual = addTotals(totals(d.positions, CURRENCY, d.forex), totals(d.metals, CURRENCY, d.forex))
  const account = agent.data.value
  return account ? addTotals(manual, accountTotals(account, CURRENCY, d.forex)) : manual
})
const brokerNotInTotal = computed(() => agent.loading.value || (agent.failed.value && agent.status.value !== 404))
const portfolioPnl = computed(() => (portfolioTotals.value ? pnlOf(portfolioTotals.value) : null))
const portfolioPnlPct = computed(() => (portfolioTotals.value ? pnlPctOf(portfolioTotals.value) : null))
const portfolioEmpty = computed(() => {
  const d = portfolio.data.value
  return !!d && !d.positions.length && !d.metals.length && !agent.data.value
})

type AllocationKind = 'stock' | 'gold' | 'silver' | 'other'

const allocation = computed(() => {
  const d = portfolio.data.value
  if (!d) return []
  const groups = new Map<string, { name: string; kind: AllocationKind; eur: number }>()
  function add(name: string, kind: AllocationKind, value: number | null, currency: string) {
    if (value === null) return
    const eur = convertCurrency(value, currency, CURRENCY, d!.forex)
    if (eur === null || eur <= 0) return
    const key = `${kind}:${name}`
    const group = groups.get(key) ?? { name, kind, eur: 0 }
    group.eur += eur
    groups.set(key, group)
  }
  d.positions.forEach(p => add(p.ticker, 'stock', p.current_value, p.currency))
  d.metals.forEach(m => add(m.metal === 'gold' ? 'gold' : 'silver', m.metal === 'gold' ? 'gold' : 'silver', m.current_value, m.currency))
  agent.data.value?.positions.forEach(p => add(p.symbol, 'stock', p.market_value, p.currency))

  const all = [...groups.values()]
  const total = all.reduce((sum, g) => sum + g.eur, 0)
  if (!total) return []
  const metals = all.filter(g => g.kind !== 'stock')
  const stocks = all.filter(g => g.kind === 'stock').sort((a, b) => b.eur - a.eur)
  const stockSlots = Math.max(ALLOCATION_ROWS - metals.length, 1)
  const rest = stocks.slice(stockSlots).reduce((sum, g) => sum + g.eur, 0)
  const rows = [
    ...stocks.slice(0, stockSlots),
    ...(rest > 0 ? [{ name: 'other', kind: 'other' as const, eur: rest }] : []),
    ...metals,
  ].sort((a, b) => b.eur - a.eur)
  return rows.map(r => ({ key: `${r.kind}:${r.name}`, name: allocationName(r.kind, r.name), pct: (r.eur / total) * 100 }))
})

const movers = computed(() => {
  const sorted = [...(watchlist.data.value ?? [])].sort((a, b) => b.change_percent - a.change_percent)
  return sorted.length <= 5 ? sorted : [...sorted.slice(0, 3), ...sorted.slice(-2)]
})

function isoDay(offsetDays: number) {
  const d = new Date()
  d.setDate(d.getDate() + offsetDays)
  return d.toISOString().slice(0, 10)
}

const upcoming = computed(() => {
  const d = events.data.value
  if (!d) return []
  const from = isoDay(0)
  const to = isoDay(EVENT_DAYS)
  const inRange = (date: string) => date >= from && date <= to
  return [
    ...d.earnings.filter(e => inRange(e.date)).map(e => ({
      key: `e-${e.ticker}-${e.date}`, date: e.date, ticker: e.ticker, kind: 'earnings' as const,
      detail: e.quarter && e.year ? t('dashboard.quarterResults', { quarter: e.quarter, year: e.year }) : t('dashboard.earnings'),
    })),
    ...d.dividends.filter(v => inRange(v.ex_date)).map(v => ({
      key: `d-${v.ticker}-${v.ex_date}`, date: v.ex_date, ticker: v.ticker, kind: 'dividend' as const,
      detail: t('dashboard.perShare', { amount: `${fmtNumber(v.amount)} ${v.currency ?? ''}`.trim() }),
    })),
  ].sort((a, b) => a.date.localeCompare(b.date)).slice(0, 5)
})

const latestNews = computed(() => (news.data.value ?? []).slice(0, NEWS_COUNT))

function allocationName(kind: AllocationKind, name: string) {
  if (kind === 'gold') return t('dashboard.gold')
  if (kind === 'silver') return t('dashboard.silver')
  if (kind === 'other') return t('dashboard.otherStocks')
  return name
}
function fmtNumber(n: number) {
  return formatNumber(n, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
function fmtEur(n: number) {
  return `${fmtNumber(n)} €`
}
function fmtSigned(n: number, suffix: string) {
  return `${n >= 0 ? '+' : '−'}${fmtNumber(Math.abs(n))}${suffix}`
}
function fmtPct(n: number) {
  return fmtSigned(n, ' %')
}
function fmtDay(iso: string) {
  return fmtDate(`${iso}T00:00:00`, { day: 'numeric', month: 'short' })
}
function fmtAgo(unixSeconds: number) {
  const hours = Math.max(0, Math.round((Date.now() / 1000 - unixSeconds) / 3600))
  return hours < 24 ? t('dashboard.hoursAgo', { n: hours }) : t('dashboard.daysAgo', { n: Math.round(hours / 24) })
}
function sym(currency: string) {
  return currency === 'EUR' ? '€' : currency === 'GBP' ? '£' : '$'
}
function signClass(n: number | null) {
  return n === null ? '' : n >= 0 ? 'pos' : 'neg'
}

const agentMessage = computed(() => {
  if (agent.status.value === 404) return t('dashboard.agentNotConnected')
  if (agent.status.value === 503) return t('dashboard.gatewayNotResponding')
  if (agent.status.value === 409) return t('dashboard.gatewayOtherAccount')
  return t('dashboard.accountFailed')
})
const agentStatus = computed(() => {
  if (agent.loading.value) return { tone: 'pending', label: t('dashboard.agentStatus.connecting') }
  if (agent.data.value) return { tone: 'ok', label: t('dashboard.agentStatus.connected') }
  if (agent.status.value === 404) return { tone: 'warn', label: t('dashboard.agentStatus.notConnected') }
  if (agent.status.value === 503) return { tone: 'error', label: t('dashboard.agentStatus.notResponding') }
  return { tone: 'error', label: t('dashboard.agentStatus.error') }
})
const agentNetLiquidation = computed(() => {
  const nl = agent.data.value?.net_liquidation ?? {}
  const currency = Object.keys(nl).sort()[0]
  return currency ? `${fmtNumber(nl[currency])} ${currency}` : '–'
})

const today = computed(() => fmtDate(new Date(), { weekday: 'long', day: 'numeric', month: 'long' }))

async function loadAll() {
  await Promise.allSettled([portfolio, agent, fearGreed, indices, watchlist, events, news].map(c => c.load()))
  loadedAt.value = new Date()
}

onMounted(loadAll)
</script>

<template>
  <div class="dashboard">
    <div class="dashboard-head">
      <h2 class="dashboard-title">{{ t('dashboard.greeting', { name: currentUser?.username ?? '' }) }}</h2>
      <span class="dashboard-date">{{ today }}</span>
      <span v-if="loadedAt" class="dashboard-updated">{{ t('dashboard.updated', { time: loadedAt.toLocaleTimeString(intlLocale, { hour: '2-digit', minute: '2-digit' }) }) }}</span>
      <button class="btn-secondary-sm" @click="loadAll">{{ t('shared.refresh') }}</button>
    </div>

    <div class="dashboard-kpis">
      <section class="dash-card">
        <span class="dash-card-label-row">
          <span class="dash-card-icon"><Icon name="briefcase" :size="16" /></span>
          <button class="dash-card-label" @click="emit('select', 'portfolio')">{{ t('dashboard.portfolio') }}</button>
        </span>
        <div v-if="portfolio.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="portfolio.failed.value" class="dash-error">{{ t('dashboard.portfolioFailed') }}</p>
        <p v-else-if="portfolioEmpty" class="dash-muted">{{ t('dashboard.portfolioEmpty') }}</p>
        <template v-else-if="portfolioTotals">
          <span class="dash-value">{{ portfolioTotals.value !== null ? fmtEur(portfolioTotals.value) : '–' }}</span>
          <span v-if="portfolioPnl !== null" :class="['dash-sub', signClass(portfolioPnl)]">
            {{ fmtSigned(portfolioPnl, ' €') }} · {{ fmtPct(portfolioPnlPct ?? 0) }}
          </span>
          <span v-if="portfolioTotals.missing" class="portfolio-stat-note">{{ missingNote(portfolioTotals.missing) }}</span>
          <span v-else-if="portfolioTotals.value === null" class="portfolio-stat-note">{{ t('dashboard.fxMissing') }}</span>
          <span v-if="brokerNotInTotal" class="portfolio-stat-note">{{ agent.loading.value ? t('dashboard.brokerLoading') : t('dashboard.brokerNotResponding') }}</span>
          <span v-else-if="portfolioTotals.cash" class="dash-muted">{{ t('dashboard.cashIncluded', { amount: fmtEur(portfolioTotals.cash) }) }}</span>
          <span v-else class="dash-muted">{{ agent.data.value ? t('dashboard.sumWithBroker') : t('dashboard.sumWithoutBroker') }}</span>
        </template>
      </section>

      <section class="dash-card dash-card--agent">
        <span class="dash-card-label-row">
          <span class="dash-card-icon"><Icon name="bot" :size="16" /></span>
          <button class="dash-card-label" @click="emit('select', 'agent')">Agent</button>
          <TradingModeBadge v-if="agent.data.value" :mode="agent.data.value.mode" />
          <span :class="['status-pill', `status-pill--${agentStatus.tone}`]">
            <span class="status-pill-dot"></span>{{ agentStatus.label }}
          </span>
        </span>
        <div v-if="agent.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <template v-else-if="agent.data.value">
          <span class="dash-value">{{ agentNetLiquidation }}</span>
          <span class="dash-sub">{{ t('dashboard.account', { account: agent.data.value.account }) }}</span>
          <span class="dash-muted">{{ t('dashboard.noPendingProposals') }}</span>
        </template>
        <p v-else :class="agent.status.value === 404 ? 'dash-muted' : 'dash-error'">{{ agentMessage }}</p>
      </section>

      <section class="dash-card">
        <span class="dash-card-label-row">
          <span class="dash-card-icon"><Icon name="gauge" :size="16" /></span>
          <button class="dash-card-label" @click="emit('select', 'sectors')">{{ t('dashboard.sentiment') }}</button>
        </span>
        <div v-if="fearGreed.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="fearGreed.failed.value" class="dash-error">{{ t('dashboard.sentimentMissing') }}</p>
        <template v-else-if="fearGreed.data.value">
          <span class="dash-value-row">
            <span class="dash-value">{{ fearGreed.data.value.score }}</span>
            <span class="dash-sub">{{ t(`sectors.levels.${fearGreedLevel(fearGreed.data.value.score)}`) }}</span>
          </span>
          <span class="dash-scale" role="img" :aria-label="`Fear & Greed ${fearGreed.data.value.score} / 100`">
            <span class="dash-scale-mark" :style="{ left: `${fearGreed.data.value.score}%` }"></span>
          </span>
          <span class="dash-muted">VIX {{ fearGreed.data.value.vix }}</span>
        </template>
      </section>

      <section class="dash-card">
        <span class="dash-card-label-row">
          <span class="dash-card-icon"><Icon name="activity" :size="16" /></span>
          <button class="dash-card-label" @click="emit('select', 'sectors')">{{ t('dashboard.indices') }}</button>
        </span>
        <div v-if="indices.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="indices.failed.value" class="dash-error">{{ t('dashboard.indicesFailed') }}</p>
        <p v-else-if="!indices.data.value?.length" class="dash-muted">{{ t('shared.noData') }}</p>
        <ul v-else class="dash-list">
          <li v-for="ix in indices.data.value" :key="ix.ticker" class="dash-list-row">
            <span>{{ ix.name }}</span>
            <span :class="['dash-strong', signClass(ix.change_percent)]">{{ fmtPct(ix.change_percent) }}</span>
          </li>
        </ul>
      </section>
    </div>

    <div class="dashboard-grid">
      <section class="dash-card">
        <div class="dash-card-head">
          <span class="dash-card-icon"><Icon name="eye" :size="16" /></span>
          <h3 class="dash-card-title">{{ t('dashboard.watchlist') }}</h3>
          <span v-if="watchlist.data.value" class="dash-muted">{{ watchlist.data.value.length }}</span>
          <button class="dash-icon-btn" :aria-label="t('dashboard.addToWatchlist')" @click="emit('select', 'stocks')">
            <Icon name="plus" :size="14" />
          </button>
          <button class="dash-link" @click="emit('select', 'stocks')">{{ t('dashboard.allLink') }}</button>
        </div>
        <div v-if="watchlist.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="watchlist.failed.value" class="dash-error">{{ t('dashboard.watchlistFailed') }}</p>
        <p v-else-if="!movers.length" class="dash-muted">{{ t('dashboard.watchlistEmpty') }}</p>
        <ul v-else class="dash-list">
          <li v-for="q in movers" :key="q.ticker">
            <button class="dash-row-btn" @click="emit('openTicker', q.ticker)">
              <span class="dash-strong">{{ q.ticker }}</span>
              <span class="dash-muted">{{ sym(q.currency) }}{{ q.current_price.toFixed(2) }}</span>
              <span :class="['dash-strong', 'dash-right', signClass(q.change_percent)]">{{ fmtPct(q.change_percent) }}</span>
            </button>
          </li>
        </ul>
        <span v-if="movers.length" class="dash-muted dash-footnote">{{ t('dashboard.biggestMovers') }}</span>
      </section>

      <section class="dash-card">
        <div class="dash-card-head">
          <span class="dash-card-icon"><Icon name="pie" :size="16" /></span>
          <h3 class="dash-card-title">{{ t('dashboard.allocation') }}</h3>
          <button class="dash-link" @click="emit('select', 'portfolio')">{{ t('dashboard.portfolioLink') }}</button>
        </div>
        <div v-if="portfolio.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="portfolio.failed.value" class="dash-error">{{ t('dashboard.portfolioFailed') }}</p>
        <p v-else-if="!allocation.length" class="dash-muted">{{ t('dashboard.noValuedPositions') }}</p>
        <ul v-else class="dash-list">
          <li v-for="a in allocation" :key="a.key" class="dash-alloc-row">
            <span class="dash-strong">{{ a.name }}</span>
            <span class="dash-bar"><span class="dash-bar-fill" :style="{ width: `${a.pct}%` }"></span></span>
            <span class="dash-right">{{ Math.round(a.pct) }} %</span>
          </li>
        </ul>
        <span v-if="portfolioTotals?.missing" class="portfolio-stat-note">{{ missingNote(portfolioTotals.missing) }}</span>
      </section>

      <section class="dash-card">
        <div class="dash-card-head">
          <span class="dash-card-icon"><Icon name="calendar" :size="16" /></span>
          <h3 class="dash-card-title">{{ t('dashboard.events') }}</h3>
          <span class="dash-muted">{{ t('dashboard.eventDays', { days: EVENT_DAYS }) }}</span>
          <button class="dash-link" @click="emit('select', 'calendars')">{{ t('dashboard.calendarsLink') }}</button>
        </div>
        <div v-if="events.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
        <p v-else-if="events.failed.value" class="dash-error">{{ t('dashboard.eventsFailed') }}</p>
        <p v-else-if="!upcoming.length" class="dash-muted">{{ t('dashboard.noEvents') }}</p>
        <ul v-else class="dash-list">
          <li v-for="e in upcoming" :key="e.key" class="dash-event-row">
            <span class="dash-muted">{{ fmtDay(e.date) }}</span>
            <span class="dash-strong">{{ e.ticker }}</span>
            <span :class="['dash-tag', `dash-tag--${e.kind}`]">{{ e.kind === 'earnings' ? t('dashboard.earnings') : t('dashboard.dividend') }}</span>
            <span class="dash-event-detail">{{ e.detail }}</span>
          </li>
        </ul>
      </section>
    </div>

    <section class="dash-card">
      <div class="dash-card-head">
        <span class="dash-card-icon"><Icon name="newspaper" :size="16" /></span>
        <h3 class="dash-card-title">{{ t('dashboard.news') }}</h3>
        <button class="dash-link" @click="emit('select', 'news')">{{ t('dashboard.newsLink') }}</button>
      </div>
      <div v-if="news.loading.value" class="dash-skeleton" role="status" :aria-label="t('shared.loading')"><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span></div>
      <p v-else-if="news.failed.value" class="dash-error">{{ t('dashboard.newsFailed') }}</p>
      <p v-else-if="!latestNews.length" class="dash-muted">{{ t('dashboard.noNews') }}</p>
      <ul v-else class="dash-list">
        <li v-for="n in latestNews" :key="n.url" class="dash-news-row">
          <span class="dash-strong">{{ n.ticker }}</span>
          <a class="dash-news-title" :href="n.url" target="_blank" rel="noopener noreferrer">{{ n.headline }}</a>
          <span class="dash-muted">{{ n.source }} · {{ fmtAgo(n.datetime) }}</span>
        </li>
      </ul>
    </section>
  </div>
</template>
