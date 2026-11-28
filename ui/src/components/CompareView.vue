<script setup lang="ts">
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref } from 'vue'
import type { StockQuote, KeyMetrics, PriceTarget } from '../types'
import { getQuote, getMetrics, getPriceTarget } from '../api'
import HelpPopover from './HelpPopover.vue'

interface StockData {
  ticker: string
  quote: StockQuote
  metrics: KeyMetrics
  target: PriceTarget | null
}

const inputA = ref('')
const inputB = ref('')
const stockA = ref<StockData | null>(null)
const stockB = ref<StockData | null>(null)
const loading = ref(false)
const error = ref('')

async function fetchStock(ticker: string): Promise<StockData> {
  const symbol = ticker.trim()
  const [quote, metrics, target] = await Promise.all([
    getQuote(symbol),
    getMetrics(symbol),
    getPriceTarget(symbol).catch(() => null),
  ])
  return { ticker: symbol, quote, metrics, target }
}

async function compare() {
  if (!inputA.value.trim() || !inputB.value.trim()) return
  loading.value = true
  error.value = ''
  stockA.value = null
  stockB.value = null
  try {
    const [a, b] = await Promise.all([
      fetchStock(inputA.value),
      fetchStock(inputB.value),
    ])
    stockA.value = a
    stockB.value = b
  } catch {
    error.value = t('tools.compare.notFound')
  } finally {
    loading.value = false
  }
}

type Better = 'a' | 'b' | null

function better(a: number | undefined | null, b: number | undefined | null, higherIsBetter = true): Better {
  if (a == null || b == null) return null
  if (a === b) return null
  return higherIsBetter ? (a > b ? 'a' : 'b') : (a < b ? 'a' : 'b')
}

function targetUpside(stock: StockData | null): number | null {
  if (!stock?.target) return null
  return ((stock.target.mean - stock.quote.current_price) / stock.quote.current_price) * 100
}

function fmt(val: number | undefined | null, suffix = '', decimals = 2): string {
  if (val == null) return '—'
  return `${val.toFixed(decimals)}${suffix}`
}

function fmtPrice(val: number | undefined | null): string {
  if (val == null) return '—'
  return `$${val.toFixed(2)}`
}

interface Row {
  label: string
  help?: string
  a: string
  b: string
  win: Better
}

function rows(): Row[] {
  if (!stockA.value || !stockB.value) return []
  const a = stockA.value
  const b = stockB.value
  const ma = a.metrics
  const mb = b.metrics
  const ua = targetUpside(a)
  const ub = targetUpside(b)

  return [
    {
      label: t('tools.compare.rows.price.label'),
      a: fmtPrice(a.quote.current_price),
      b: fmtPrice(b.quote.current_price),
      win: null,
    },
    {
      label: t('tools.compare.rows.change.label'),
      help: t('tools.compare.rows.change.help'),
      a: fmt(a.quote.change_percent, '%'),
      b: fmt(b.quote.change_percent, '%'),
      win: better(a.quote.change_percent, b.quote.change_percent),
    },
    {
      label: t('tools.compare.rows.pe.label'),
      help: t('tools.compare.rows.pe.help'),
      a: fmt(ma.pe),
      b: fmt(mb.pe),
      win: ma.pe && mb.pe && ma.pe > 0 && mb.pe > 0 ? better(ma.pe, mb.pe, false) : null,
    },
    {
      label: t('tools.compare.rows.eps.label'),
      help: t('tools.compare.rows.eps.help'),
      a: fmt(ma.eps, '', 2),
      b: fmt(mb.eps, '', 2),
      win: better(ma.eps, mb.eps),
    },
    {
      label: t('tools.compare.rows.pb.label'),
      help: t('tools.compare.rows.pb.help'),
      a: fmt(ma.pb),
      b: fmt(mb.pb),
      win: ma.pb && mb.pb && ma.pb > 0 && mb.pb > 0 ? better(ma.pb, mb.pb, false) : null,
    },
    {
      label: t('tools.compare.rows.dividend.label'),
      help: t('tools.compare.rows.dividend.help'),
      a: fmt(ma.dividend_yield, '%'),
      b: fmt(mb.dividend_yield, '%'),
      win: better(ma.dividend_yield, mb.dividend_yield),
    },
    {
      label: t('tools.compare.rows.grossMargin.label'),
      help: t('tools.compare.rows.grossMargin.help'),
      a: fmt(ma.gross_margin, '%'),
      b: fmt(mb.gross_margin, '%'),
      win: better(ma.gross_margin, mb.gross_margin),
    },
    {
      label: t('tools.compare.rows.netMargin.label'),
      help: t('tools.compare.rows.netMargin.help'),
      a: fmt(ma.net_margin, '%'),
      b: fmt(mb.net_margin, '%'),
      win: better(ma.net_margin, mb.net_margin),
    },
    {
      label: t('tools.compare.rows.roe.label'),
      help: t('tools.compare.rows.roe.help'),
      a: fmt(ma.roe, '%'),
      b: fmt(mb.roe, '%'),
      win: better(ma.roe, mb.roe),
    },
    {
      label: t('tools.compare.rows.revenueGrowth.label'),
      help: t('tools.compare.rows.revenueGrowth.help'),
      a: fmt(ma.revenue_growth, '%'),
      b: fmt(mb.revenue_growth, '%'),
      win: better(ma.revenue_growth, mb.revenue_growth),
    },
    {
      label: t('tools.compare.rows.high52.label'),
      help: t('tools.compare.rows.high52.help'),
      a: fmtPrice(ma.week_52_high),
      b: fmtPrice(mb.week_52_high),
      win: null,
    },
    {
      label: t('tools.compare.rows.low52.label'),
      help: t('tools.compare.rows.low52.help'),
      a: fmtPrice(ma.week_52_low),
      b: fmtPrice(mb.week_52_low),
      win: null,
    },
    {
      label: t('tools.compare.rows.target.label'),
      help: t('tools.compare.rows.target.help'),
      a: a.target ? fmtPrice(a.target.mean) : '—',
      b: b.target ? fmtPrice(b.target.mean) : '—',
      win: better(ua, ub),
    },
    {
      label: t('tools.compare.rows.upside.label'),
      help: t('tools.compare.rows.upside.help'),
      a: ua != null ? `${ua >= 0 ? '+' : ''}${ua.toFixed(1)}%` : '—',
      b: ub != null ? `${ub >= 0 ? '+' : ''}${ub.toFixed(1)}%` : '—',
      win: better(ua, ub),
    },
  ]
}

function winCount(side: 'a' | 'b'): number {
  return rows().filter(r => r.win === side).length
}
</script>

<template>
  <div class="compare-view">
    <PageHeader :title="t('tools.compare.title')" icon="calculator" :description="t('tools.compare.description')" />
    <div class="panel">
    <div class="compare-inputs">
      <input
        v-model="inputA"
        :placeholder="t('tools.compare.first')"
        class="compare-input"
        @keyup.enter="compare"
      />
      <span class="compare-vs">vs</span>
      <input
        v-model="inputB"
        :placeholder="t('tools.compare.second')"
        class="compare-input"
        @keyup.enter="compare"
      />
      <button class="btn-primary" :disabled="loading" @click="compare">
        {{ loading ? t('shared.loading') : t('tools.compare.compare') }}
      </button>
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <div v-if="stockA && stockB" class="compare-table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th class="compare-th-label"></th>
            <th class="compare-th-stock">
              <span class="compare-ticker">{{ stockA.ticker }}</span>
              <span class="compare-win-badge" v-if="winCount('a') > winCount('b')">{{ t('tools.compare.better') }}</span>
            </th>
            <th class="compare-th-stock">
              <span class="compare-ticker">{{ stockB.ticker }}</span>
              <span class="compare-win-badge" v-if="winCount('b') > winCount('a')">{{ t('tools.compare.better') }}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows()" :key="row.label">
            <td class="compare-label">
              {{ row.label }}
              <HelpPopover v-if="row.help" :text="row.help" />
            </td>
            <td :class="['compare-val', row.win === 'a' ? 'compare-win' : '']">{{ row.a }}</td>
            <td :class="['compare-val', row.win === 'b' ? 'compare-win' : '']">{{ row.b }}</td>
          </tr>
        </tbody>
        <tfoot>
          <tr>
            <td class="compare-label"><strong>{{ t('tools.compare.betterMetrics') }}</strong></td>
            <td class="compare-val"><strong>{{ winCount('a') }}</strong></td>
            <td class="compare-val"><strong>{{ winCount('b') }}</strong></td>
          </tr>
        </tfoot>
      </table>
      <p class="compare-note">{{ t('tools.compare.note') }}</p>
    </div>
    </div>
  </div>
</template>
