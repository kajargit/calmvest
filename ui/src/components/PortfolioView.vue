<script setup lang="ts">
import { apiErrorMessage } from '../agentLimits'
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import TradingModeBadge from './TradingModeBadge.vue'
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import type { PortfolioPosition, ForexRates, MetalPosition, MetalPrices, BrokerAccount } from '../types'
import { totals, addTotals, pnlOf, pnlPctOf, missingNote, accountTotals, brokerStateFromStatus, type BrokerState } from '../composables/usePortfolioTotals'
import { dashboardApi, getPortfolio, addPosition, updatePosition, removePosition, analyzePortfolio, getForexRate, getMetals, addMetal, updateMetal, removeMetal, getMetalPrices } from '../api'


const positions = ref<PortfolioPosition[]>([])
const metals = ref<MetalPosition[]>([])
const metalPrices = ref<MetalPrices | null>(null)
const loading = ref(false)
const saving = ref(false)
const metalSaving = ref(false)
const error = ref('')
const metalError = ref('')
const forexRates = ref<ForexRates | null>(null)

const analysis = ref<string | null>(null)
const analysisError = ref('')
const loadingAnalysis = ref(false)

const form = ref({ ticker: '', shares: '', avg_price: '', currency: 'USD' })
const editingId = ref<string | null>(null)

const metalForm = ref({ metal: 'gold', amount: '', total_cost: '', unit: 'g' as 'g' | 'oz', currency: 'EUR' })
const editingMetalId = ref<string | null>(null)

watch(() => form.value.ticker, (ticker) => {
  if (editingId.value) return
  const symbol = ticker.trim().toUpperCase()
  if (symbol.endsWith('.L')) form.value.currency = 'GBP'
  else if (symbol.endsWith('.TL') || symbol.endsWith('.RG') || symbol.endsWith('.VS') || symbol.endsWith('.DE')) form.value.currency = 'EUR'
  else if (symbol.length > 0) form.value.currency = 'USD'
})

const broker = ref<BrokerAccount | null>(null)
const brokerState = ref<BrokerState>('loading')

async function loadBroker() {
  brokerState.value = 'loading'
  try {
    broker.value = await dashboardApi.brokerAccount()
    brokerState.value = 'ok'
  } catch (e) {
    broker.value = null
    brokerState.value = brokerStateFromStatus(axios.isAxiosError(e) ? e.response?.status ?? null : null)
  }
}

onMounted(() => {
  load()
  loadBroker()
})

async function load() {
  loading.value = true
  analysis.value = null
  try {
    const [pos, forex, m, mp] = await Promise.all([
      getPortfolio(),
      getForexRate(),
      getMetals(),
      getMetalPrices().catch(() => null),
    ])
    positions.value = pos
    forexRates.value = forex
    metals.value = m
    metalPrices.value = mp
  } finally {
    loading.value = false
  }
}

async function fetchAnalysis() {
  loadingAnalysis.value = true
  analysisError.value = ''
  try {
    const data = await analyzePortfolio()
    analysis.value = data.text
  } catch (e) {
    analysis.value = null
    analysisError.value = apiErrorMessage(e, 'portfolio.analysisFailed')
  } finally { loadingAnalysis.value = false }
}

async function save() {
  const ticker = form.value.ticker.trim()
  const shares = parseFloat(form.value.shares)
  const avg_price = parseFloat(form.value.avg_price)
  const currency = form.value.currency
  if (!ticker || isNaN(shares) || shares <= 0 || isNaN(avg_price) || avg_price <= 0) {
    error.value = t('portfolio.fillAllFields')
    return
  }
  error.value = ''
  saving.value = true
  try {
    if (editingId.value) {
      await updatePosition(editingId.value, ticker, shares, avg_price, currency)
    } else {
      await addPosition(ticker, shares, avg_price, currency)
    }
    form.value = { ticker: '', shares: '', avg_price: '', currency: 'USD' }
    editingId.value = null
    analysis.value = null
    await load()
  } finally {
    saving.value = false
  }
}

function startEdit(pos: PortfolioPosition) {
  editingId.value = pos.id
  form.value = {
    ticker: pos.ticker,
    shares: pos.shares.toString(),
    avg_price: pos.avg_price.toString(),
    currency: pos.currency,
  }
}

function cancelEdit() {
  editingId.value = null
  form.value = { ticker: '', shares: '', avg_price: '', currency: 'USD' }
  error.value = ''
}

async function remove(id: string) {
  await removePosition(id)
  if (editingId.value === id) cancelEdit()
  analysis.value = null
  await load()
}

async function saveMetal() {
  const amount = parseFloat(metalForm.value.amount)
  const total_cost = parseFloat(metalForm.value.total_cost)
  if (isNaN(amount) || amount <= 0 || isNaN(total_cost) || total_cost < 0) {
    metalError.value = t('portfolio.fillAllFields')
    return
  }
  const avg_price = total_cost / amount
  metalError.value = ''
  metalSaving.value = true
  try {
    if (editingMetalId.value) {
      await updateMetal(editingMetalId.value, metalForm.value.metal, amount, metalForm.value.unit, avg_price, metalForm.value.currency)
    } else {
      await addMetal(metalForm.value.metal, amount, metalForm.value.unit, avg_price, metalForm.value.currency)
    }
    metalForm.value = { metal: 'gold', amount: '', total_cost: '', unit: 'g', currency: 'EUR' }
    editingMetalId.value = null
    await load()
  } finally {
    metalSaving.value = false
  }
}

function startEditMetal(m: MetalPosition) {
  editingMetalId.value = m.id
  metalForm.value = {
    metal: m.metal,
    amount: m.amount.toString(),
    total_cost: (m.avg_price * m.amount).toFixed(2),
    unit: m.unit,
    currency: m.currency,
  }
}

function cancelEditMetal() {
  editingMetalId.value = null
  metalForm.value = { metal: 'gold', amount: '', total_cost: '', unit: 'g', currency: 'EUR' }
  metalError.value = ''
}

async function removeMetal2(id: string) {
  await removeMetal(id)
  if (editingMetalId.value === id) cancelEditMetal()
  await load()
}

function metalLabel(metal: string) {
  return metal === 'gold' ? t('portfolio.gold') : t('portfolio.silver')
}

function refPrice(): string {
  if (!metalPrices.value) return ''
  const mp = metalPrices.value
  const u = metalForm.value.unit
  const c = metalForm.value.currency
  const gold = c === 'EUR'
    ? (u === 'g' ? mp.gold_eur_g : mp.gold_eur_oz)
    : (u === 'g' ? mp.gold_usd_g : mp.gold_usd_oz)
  const silver = c === 'EUR'
    ? (u === 'g' ? mp.silver_eur_g : mp.silver_eur_oz)
    : (u === 'g' ? mp.silver_usd_g : mp.silver_usd_oz)
  const s = sym(c)
  return t('portfolio.referencePrice', { gold: gold ? s + fmt(gold) : '–', silver: silver ? s + fmt(silver) : '–', unit: u })
}

const displayCurrency = ref<'EUR' | 'USD' | 'GBP'>('EUR')

const stockTotals = computed(() => totals(positions.value, displayCurrency.value, forexRates.value))
const metalTotals = computed(() => totals(metals.value, displayCurrency.value, forexRates.value))
const brokerTotals = computed(() => (broker.value ? accountTotals(broker.value, displayCurrency.value, forexRates.value) : null))
const brokerCash = computed(() => brokerTotals.value?.cash ?? null)
const brokerPnl = computed(() => (brokerTotals.value ? pnlOf(brokerTotals.value) : null))
const brokerNotInTotal = computed(() => brokerState.value === 'loading' || brokerState.value === 'unavailable')
const allTotals = computed(() => {
  const manual = addTotals(stockTotals.value, metalTotals.value)
  return brokerTotals.value ? addTotals(manual, brokerTotals.value) : manual
})

const displayStocksTotal = computed(() => stockTotals.value.value)
const displayStocksCost = computed(() => stockTotals.value.cost)
const displayStocksPnl = computed(() => pnlOf(stockTotals.value))
const displayStocksPnlPct = computed(() => pnlPctOf(stockTotals.value))

const displayMetalsTotal = computed(() => metalTotals.value.value)
const displayMetalsCost = computed(() => metalTotals.value.cost)
const displayMetalsPnl = computed(() => pnlOf(metalTotals.value))
const displayMetalsPnlPct = computed(() => pnlPctOf(metalTotals.value))

const displayTotal = computed(() => allTotals.value.value)
const displayCost = computed(() => allTotals.value.cost)
const displayPnl = computed(() => pnlOf(allTotals.value))
const displayPnlPct = computed(() => pnlPctOf(allTotals.value))
const needsConversion = computed(() =>
  positions.value.some(p => p.currency !== displayCurrency.value) ||
  metals.value.some(m => m.currency !== displayCurrency.value) ||
  (broker.value?.positions.some(p => p.currency !== displayCurrency.value) ?? false) ||
  Object.keys(broker.value?.cash ?? {}).some(c => c !== displayCurrency.value)
)

function fmt(n: number) { return n.toFixed(2) }
function fmtPct(n: number) { return (n >= 0 ? '+' : '') + n.toFixed(2) + '%' }
function pnlClass(n: number | null) { return n === null ? '' : n >= 0 ? 'pos' : 'neg' }
function sym(currency: string) { return currency === 'EUR' ? '€' : currency === 'GBP' ? '£' : '$' }
</script>

<template>
  <div class="portfolio-view">
    <PageHeader :title="t('portfolio.title')" icon="briefcase" :description="t('portfolio.description')">
      <div v-if="positions.length || metals.length || broker" class="portfolio-summary">

        <div class="portfolio-stat">
          <span class="portfolio-stat-label">{{ t('portfolio.total') }}</span>
          <span class="portfolio-stat-val">
            {{ displayTotal !== null ? sym(displayCurrency) + fmt(displayTotal) : '–' }}
          </span>
          <span v-if="allTotals.missing" class="portfolio-stat-note">{{ missingNote(allTotals.missing) }}</span>
          <span v-if="brokerNotInTotal" class="portfolio-stat-note">{{ brokerState === 'loading' ? t('portfolio.brokerLoading') : t('portfolio.brokerNotResponding') }}</span>
          <span v-else-if="brokerTotals" class="portfolio-stat-sub">
            {{ t('portfolio.includesBroker', { value: brokerTotals.value !== null ? sym(displayCurrency) + fmt(brokerTotals.value) : '–' }) }}<template v-if="brokerCash">{{ t('portfolio.includesCash', { value: sym(displayCurrency) + fmt(brokerCash) }) }}</template>
          </span>
        </div>
        <div class="portfolio-stat">
          <span class="portfolio-stat-label">{{ t('portfolio.invested') }}</span>
          <span class="portfolio-stat-val">
            {{ displayCost !== null ? sym(displayCurrency) + fmt(displayCost) : '–' }}
          </span>
        </div>
        <div class="portfolio-stat">
          <span class="portfolio-stat-label">{{ t('portfolio.pnl') }}</span>
          <span v-if="displayPnl !== null" :class="['portfolio-stat-val', 'portfolio-pnl', displayPnl >= 0 ? 'pos' : 'neg']">
            {{ displayPnl >= 0 ? '+' : '' }}{{ sym(displayCurrency) }}{{ fmt(Math.abs(displayPnl)) }}
            <span class="portfolio-pnl-pct">{{ fmtPct(displayPnlPct!) }}</span>
          </span>
          <span v-else class="portfolio-stat-val">–</span>
        </div>

        <div class="portfolio-summary-right">
          <div class="currency-toggle">
            <button :class="['btn-currency', displayCurrency === 'EUR' ? 'active' : '']" @click="displayCurrency = 'EUR'">EUR</button>
            <button :class="['btn-currency', displayCurrency === 'USD' ? 'active' : '']" @click="displayCurrency = 'USD'">USD</button>
            <button :class="['btn-currency', displayCurrency === 'GBP' ? 'active' : '']" @click="displayCurrency = 'GBP'">GBP</button>
          </div>
          <div v-if="needsConversion && forexRates" class="portfolio-forex">{{ t('portfolio.converted') }}</div>
          <div v-if="needsConversion && !forexRates" class="portfolio-forex">{{ t('portfolio.noRate') }}</div>
          <button
            class="btn-analyze-portfolio"
            :disabled="loadingAnalysis"
            @click="fetchAnalysis"
          >
            {{ loadingAnalysis ? t('portfolio.analyzing') : t('portfolio.analyze') }}
          </button>
          <span v-if="analysis" class="analyze-refresh-hint">{{ t('portfolio.analyzeAgain') }}</span>
        </div>

      </div>
    </PageHeader>
    <div v-if="analysisError || analysis" class="page-header-extra">
      <p v-if="analysisError" class="error-text">{{ analysisError }}</p>
      <div v-if="analysis" class="portfolio-analysis">
        <div class="portfolio-analysis-text">{{ analysis }}</div>
      </div>
    </div>

    <div class="panel">
      <div class="portfolio-panel-head">
        <h3 class="panel-title">{{ t('portfolio.manualTitle') }}</h3>
        <p class="portfolio-panel-intro">{{ t('portfolio.manualIntro') }}</p>
      </div>
      <div v-if="loading" class="loading">{{ t('shared.loading') }}</div>
      <template v-else>

        <div class="stocks-section">
          <h4 class="portfolio-form-title metals-section-title">{{ t('portfolio.securities') }}</h4>
          <div v-if="positions.length" class="section-summary">
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.value') }}</span>
              <span class="portfolio-stat-val">{{ displayStocksTotal !== null ? sym(displayCurrency) + fmt(displayStocksTotal) : '–' }}</span>
              <span v-if="stockTotals.missing" class="portfolio-stat-note">{{ missingNote(stockTotals.missing) }}</span>
            </div>
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.invested') }}</span>
              <span class="portfolio-stat-val">{{ displayStocksCost !== null ? sym(displayCurrency) + fmt(displayStocksCost) : '–' }}</span>
            </div>
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.pnl') }}</span>
              <span v-if="displayStocksPnl !== null" :class="['portfolio-stat-val', 'portfolio-pnl', displayStocksPnl >= 0 ? 'pos' : 'neg']">
                {{ displayStocksPnl >= 0 ? '+' : '' }}{{ sym(displayCurrency) }}{{ fmt(Math.abs(displayStocksPnl)) }}
                <span class="portfolio-pnl-pct">{{ fmtPct(displayStocksPnlPct!) }}</span>
              </span>
              <span v-else class="portfolio-stat-val">–</span>
            </div>
          </div>
          <p v-if="!positions.length" class="empty-insider">{{ t('portfolio.noSecurities') }}</p>

          <table v-if="positions.length" class="insider-table portfolio-table">
            <thead>
              <tr>
                <th>Ticker</th>
                <th>{{ t('portfolio.shares') }}</th>
                <th>{{ t('portfolio.avgPrice') }}</th>
                <th>{{ t('portfolio.currentPrice') }}</th>
                <th>{{ t('portfolio.value') }}</th>
                <th>{{ t('portfolio.cost') }}</th>
                <th>P&amp;L</th>
                <th>P&amp;L %</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="pos in positions" :key="pos.ticker">
                <td><span class="watch-ticker">{{ pos.ticker }}</span></td>
                <td>{{ pos.shares % 1 === 0 ? pos.shares.toFixed(0) : pos.shares.toFixed(4) }}</td>
                <td>{{ sym(pos.currency) }}{{ fmt(pos.avg_price) }}</td>
                <td v-if="pos.current_price !== null">{{ sym(pos.currency) }}{{ fmt(pos.current_price) }}</td>
                <td v-else class="price-missing" :title="t('portfolio.priceMissing')">–</td>
                <td><strong>{{ pos.current_value !== null ? sym(pos.currency) + fmt(pos.current_value) : '–' }}</strong></td>
                <td class="insider-date">{{ sym(pos.currency) }}{{ fmt(pos.cost_basis) }}</td>
                <td :class="pnlClass(pos.pnl)">
                  <template v-if="pos.pnl !== null">{{ pos.pnl >= 0 ? '+' : '' }}{{ sym(pos.currency) }}{{ fmt(Math.abs(pos.pnl)) }}</template>
                  <template v-else>–</template>
                </td>
                <td :class="pnlClass(pos.pnl_percent)">
                  {{ pos.pnl_percent !== null ? fmtPct(pos.pnl_percent) : '–' }}
                </td>
                <td class="portfolio-actions">
                  <button class="btn-edit" @click="startEdit(pos)" :title="t('portfolio.edit')">✏️</button>
                  <button class="btn-remove" @click="remove(pos.id)">×</button>
                </td>
              </tr>
            </tbody>
          </table>

          <div class="portfolio-form">
            <h4 class="portfolio-form-title">{{ editingId ? t('portfolio.editPosition') : t('portfolio.addPosition') }}</h4>
            <div class="portfolio-form-row">
              <input
                v-model="form.ticker"
                :placeholder="t('portfolio.tickerPlaceholder')"
                class="ticker-input"
                @keyup.enter="save"
              />
              <input
                v-model="form.shares"
                :placeholder="t('portfolio.sharesPlaceholder')"
                type="number"
                min="0"
                step="any"
                class="ticker-input"
                @keyup.enter="save"
              />
              <input
                v-model="form.avg_price"
                :placeholder="t('portfolio.pricePlaceholder', { currency: sym(form.currency) })"
                type="number"
                min="0"
                step="any"
                class="ticker-input"
                @keyup.enter="save"
              />
              <div class="currency-toggle">
                <button :class="['btn-currency', form.currency === 'USD' ? 'active' : '']" type="button" @click="form.currency = 'USD'">USD</button>
                <button :class="['btn-currency', form.currency === 'EUR' ? 'active' : '']" type="button" @click="form.currency = 'EUR'">EUR</button>
                <button :class="['btn-currency', form.currency === 'GBP' ? 'active' : '']" type="button" @click="form.currency = 'GBP'">GBP</button>
              </div>
              <button class="btn-add" :disabled="saving" @click="save">
                {{ saving ? '...' : editingId ? '✓' : '+' }}
              </button>
              <button v-if="editingId" class="btn-cancel" @click="cancelEdit">✕</button>
            </div>
            <p v-if="error" class="error-text">{{ error }}</p>
          </div>
        </div>

        <div class="metals-section">
          <h4 class="portfolio-form-title metals-section-title">{{ t('portfolio.metals') }}</h4>
          <div v-if="metals.length" class="section-summary">
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.value') }}</span>
              <span class="portfolio-stat-val">{{ displayMetalsTotal !== null ? sym(displayCurrency) + fmt(displayMetalsTotal) : '–' }}</span>
              <span v-if="metalTotals.missing" class="portfolio-stat-note">{{ missingNote(metalTotals.missing) }}</span>
            </div>
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.invested') }}</span>
              <span class="portfolio-stat-val">{{ displayMetalsCost !== null ? sym(displayCurrency) + fmt(displayMetalsCost) : '–' }}</span>
            </div>
            <div class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('portfolio.pnl') }}</span>
              <span v-if="displayMetalsPnl !== null" :class="['portfolio-stat-val', 'portfolio-pnl', displayMetalsPnl >= 0 ? 'pos' : 'neg']">
                {{ displayMetalsPnl >= 0 ? '+' : '' }}{{ sym(displayCurrency) }}{{ fmt(Math.abs(displayMetalsPnl)) }}
                <span class="portfolio-pnl-pct">{{ fmtPct(displayMetalsPnlPct!) }}</span>
              </span>
              <span v-else class="portfolio-stat-val">–</span>
            </div>
          </div>

          <table v-if="metals.length" class="insider-table portfolio-table">
            <thead>
              <tr>
                <th>{{ t('portfolio.metal') }}</th>
                <th>{{ t('portfolio.amount') }}</th>
                <th>{{ t('portfolio.avgPrice') }}</th>
                <th>{{ t('portfolio.currentPrice') }}</th>
                <th>{{ t('portfolio.value') }}</th>
                <th>{{ t('portfolio.cost') }}</th>
                <th>P&amp;L</th>
                <th>P&amp;L %</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in metals" :key="m.id">
                <td><span class="watch-ticker">{{ metalLabel(m.metal) }}</span></td>
                <td>{{ m.amount % 1 === 0 ? m.amount.toFixed(0) : m.amount.toFixed(3) }} {{ m.unit }}</td>
                <td>{{ sym(m.currency) }}{{ fmt(m.avg_price) }}/{{ m.unit }}</td>
                <td v-if="m.current_price !== null">{{ sym(m.currency) }}{{ fmt(m.current_price) }}/{{ m.unit }}</td>
                <td v-else class="price-missing" :title="t('portfolio.priceMissing')">–</td>
                <td><strong>{{ m.current_value !== null ? sym(m.currency) + fmt(m.current_value) : '–' }}</strong></td>
                <td class="insider-date">{{ sym(m.currency) }}{{ fmt(m.cost_basis) }}</td>
                <td :class="pnlClass(m.pnl)">
                  <template v-if="m.pnl !== null">{{ m.pnl >= 0 ? '+' : '' }}{{ sym(m.currency) }}{{ fmt(Math.abs(m.pnl)) }}</template>
                  <template v-else>–</template>
                </td>
                <td :class="pnlClass(m.pnl_percent)">{{ m.pnl_percent !== null ? fmtPct(m.pnl_percent) : '–' }}</td>
                <td class="portfolio-actions">
                  <button class="btn-edit" @click="startEditMetal(m)" :title="t('portfolio.edit')">✏️</button>
                  <button class="btn-remove" @click="removeMetal2(m.id)">×</button>
                </td>
              </tr>
            </tbody>
          </table>

          <div class="portfolio-form">
            <h4 class="portfolio-form-title">{{ editingMetalId ? t('portfolio.editPosition') : t('portfolio.addMetal') }}</h4>
            <div class="portfolio-form-row">
              <select v-model="metalForm.metal" class="ticker-input metal-select">
                <option value="gold">{{ t('portfolio.gold') }}</option>
                <option value="silver">{{ t('portfolio.silver') }}</option>
              </select>
              <input
                v-model="metalForm.amount"
                :placeholder="t('portfolio.amount')"
                type="number" min="0" step="any"
                class="ticker-input"
                @keyup.enter="saveMetal"
              />
              <div class="currency-toggle">
                <button :class="['btn-currency', metalForm.unit === 'g' ? 'active' : '']" type="button" @click="metalForm.unit = 'g'">g</button>
                <button :class="['btn-currency', metalForm.unit === 'oz' ? 'active' : '']" type="button" @click="metalForm.unit = 'oz'">oz</button>
              </div>
              <input
                v-model="metalForm.total_cost"
                :placeholder="t('portfolio.totalCostPlaceholder', { currency: sym(metalForm.currency) })"
                type="number" min="0" step="any"
                class="ticker-input"
                @keyup.enter="saveMetal"
              />
              <div class="currency-toggle">
                <button :class="['btn-currency', metalForm.currency === 'EUR' ? 'active' : '']" type="button" @click="metalForm.currency = 'EUR'">EUR</button>
                <button :class="['btn-currency', metalForm.currency === 'USD' ? 'active' : '']" type="button" @click="metalForm.currency = 'USD'">USD</button>
              </div>
              <button class="btn-add" :disabled="metalSaving" @click="saveMetal">
                {{ metalSaving ? '...' : editingMetalId ? '✓' : '+' }}
              </button>
              <button v-if="editingMetalId" class="btn-cancel" @click="cancelEditMetal">✕</button>
            </div>
            <p v-if="metalError" class="error-text">{{ metalError }}</p>
            <p v-if="metalPrices" class="metal-ref-price">{{ refPrice() }}</p>
          </div>
        </div>
      </template>
    </div>

    <div v-if="brokerState !== 'none'" class="panel portfolio-broker-panel">
      <div class="portfolio-panel-head">
        <div class="ibkr-section-head">
          <h3 class="panel-title">{{ t('portfolio.brokerTitle') }}</h3>
          <TradingModeBadge v-if="broker" :mode="broker.mode" />
          <span v-if="brokerState === 'loading'" class="status-pill status-pill--pending"><span class="status-pill-dot"></span>{{ t('portfolio.connecting') }}</span>
          <span v-else-if="brokerState === 'ok'" class="status-pill status-pill--ok"><span class="status-pill-dot"></span>{{ t('portfolio.connected') }}</span>
          <span v-else class="status-pill status-pill--error"><span class="status-pill-dot"></span>{{ t('portfolio.notResponding') }}</span>
          <span v-if="broker" class="ibkr-account">{{ t('portfolio.account', { account: broker.account }) }}</span>
        </div>
        <p class="portfolio-panel-intro">{{ t('portfolio.brokerIntro') }}</p>
      </div>

      <div v-if="brokerState === 'loading'" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
        <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
      </div>
      <p v-else-if="brokerState === 'unavailable'" class="error-text">
        {{ t('portfolio.gatewayDown') }}
        <button class="dash-link ibkr-retry" @click="loadBroker">{{ t('portfolio.retry') }}</button>
      </p>
      <template v-else-if="broker && brokerTotals">
        <div class="section-summary">
          <div class="portfolio-stat">
            <span class="portfolio-stat-label">{{ t('portfolio.value') }}</span>
            <span class="portfolio-stat-val">{{ brokerTotals.value !== null ? sym(displayCurrency) + fmt(brokerTotals.value) : '–' }}</span>
            <span v-if="brokerTotals.missing" class="portfolio-stat-note">{{ missingNote(brokerTotals.missing) }}</span>
          </div>
          <div class="portfolio-stat">
            <span class="portfolio-stat-label">{{ t('portfolio.cash') }}</span>
            <span class="portfolio-stat-val">{{ brokerCash !== null ? sym(displayCurrency) + fmt(brokerCash) : '–' }}</span>
          </div>
          <div class="portfolio-stat">
            <span class="portfolio-stat-label">{{ t('portfolio.pnl') }}</span>
            <span v-if="brokerPnl !== null" :class="['portfolio-stat-val', 'portfolio-pnl', pnlClass(brokerPnl)]">
              {{ brokerPnl >= 0 ? '+' : '' }}{{ sym(displayCurrency) }}{{ fmt(Math.abs(brokerPnl)) }}
            </span>
            <span v-else class="portfolio-stat-val">–</span>
          </div>
        </div>
        <p v-if="!broker.positions.length" class="empty-insider">{{ t('portfolio.noPositions') }}</p>
        <table v-else class="insider-table portfolio-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>{{ t('portfolio.amount') }}</th>
              <th>{{ t('portfolio.avgPrice') }}</th>
              <th>{{ t('portfolio.marketPrice') }}</th>
              <th>{{ t('portfolio.value') }}</th>
              <th>P&amp;L</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="pos in broker.positions" :key="`${pos.symbol}-${pos.sec_type}`">
              <td><strong>{{ pos.symbol }}</strong></td>
              <td>{{ pos.quantity }}</td>
              <td>{{ sym(pos.currency) }}{{ fmt(pos.avg_cost) }}</td>
              <td>
                <template v-if="pos.market_price !== null">{{ sym(pos.currency) }}{{ fmt(pos.market_price) }}</template>
                <span v-else class="price-missing" :title="t('portfolio.priceMissing')">–</span>
              </td>
              <td>
                <template v-if="pos.market_value !== null">{{ sym(pos.currency) }}{{ fmt(pos.market_value) }}</template>
                <span v-else class="price-missing" :title="t('portfolio.priceMissing')">–</span>
              </td>
              <td :class="pnlClass(pos.unrealized_pnl)">
                <template v-if="pos.unrealized_pnl !== null">{{ pos.unrealized_pnl >= 0 ? '+' : '' }}{{ sym(pos.currency) }}{{ fmt(Math.abs(pos.unrealized_pnl)) }}</template>
                <span v-else class="price-missing" :title="t('portfolio.priceMissing')">–</span>
              </td>
            </tr>
          </tbody>
        </table>
      </template>
    </div>
  </div>
</template>
