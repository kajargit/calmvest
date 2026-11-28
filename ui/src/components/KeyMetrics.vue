<script setup lang="ts">
import { t, language } from '../i18n'
import { ref, nextTick } from 'vue'
import type { KeyMetrics } from '../types'
import HelpPopover from './HelpPopover.vue'
import { explainMetric } from '../api'

const props = defineProps<{ data: KeyMetrics; ticker: string }>()

const explanations = ref<Record<string, string>>({})
const loading = ref<string | null>(null)
const active = ref<string | null>(null)
const activeLabel = ref('')
const arrowLeft = ref(20)
const gridRef = ref<HTMLElement | null>(null)

type MetricKey = 'pe' | 'eps' | 'pb' | 'div' | 'gm' | 'nm' | 'roe' | 'rg'

async function explain(metric: MetricKey, value: string) {
  const key = `${language.value}:${metric}`
  const label = t(`metrics.${metric}.full`)
  if (active.value === key) { active.value = null; activeLabel.value = ''; return }
  active.value = key
  activeLabel.value = `${label}: ${value}`

  await nextTick()
  const card = gridRef.value?.querySelector(`[data-key="${metric}"]`) as HTMLElement | null
  if (card && gridRef.value) {
    const cardRect = card.getBoundingClientRect()
    const gridRect = gridRef.value.getBoundingClientRect()
    arrowLeft.value = cardRect.left - gridRect.left + cardRect.width / 2
  }

  if (explanations.value[key]) return
  loading.value = key
  try {
    const data = await explainMetric(props.ticker, label, value)
    explanations.value[key] = data.explanation
  } finally {
    loading.value = null
  }
}

function pct(val?: number) {
  return val != null ? `${val.toFixed(2)}%` : null
}
function num(val?: number, decimals = 2) {
  return val != null ? val.toFixed(decimals) : null
}
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('metrics.title') }} <HelpPopover :text="t('metrics.help')" /></h3>
    <div class="metrics-grid" ref="gridRef">

      <div v-if="num(data.pe)" data-key="pe" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:pe` }" :title="t('metrics.clickForAi')" @click="explain('pe', num(data.pe)!)">
        <span class="metric-label">P/E</span>
        <span class="metric-value">{{ num(data.pe) }}</span>
        <span class="metric-desc">{{ t('metrics.pe.desc') }}</span>
        <span v-if="active !== `${language}:pe`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="num(data.eps)" data-key="eps" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:eps` }" :title="t('metrics.clickForAi')" @click="explain('eps', `$${num(data.eps)}`)">
        <span class="metric-label">EPS</span>
        <span class="metric-value">${{ num(data.eps) }}</span>
        <span class="metric-desc">{{ t('metrics.eps.desc') }}</span>
        <span v-if="active !== `${language}:eps`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="num(data.pb)" data-key="pb" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:pb` }" :title="t('metrics.clickForAi')" @click="explain('pb', num(data.pb)!)">
        <span class="metric-label">P/B</span>
        <span class="metric-value">{{ num(data.pb) }}</span>
        <span class="metric-desc">{{ t('metrics.pb.desc') }}</span>
        <span v-if="active !== `${language}:pb`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="pct(data.dividend_yield)" data-key="div" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:div` }" :title="t('metrics.clickForAi')" @click="explain('div', pct(data.dividend_yield)!)">
        <span class="metric-label">{{ t('metrics.div.label') }}</span>
        <span class="metric-value">{{ pct(data.dividend_yield) }}</span>
        <span class="metric-desc">{{ t('metrics.div.desc') }}</span>
        <span v-if="active !== `${language}:div`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="pct(data.gross_margin)" data-key="gm" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:gm` }" :title="t('metrics.clickForAi')" @click="explain('gm', pct(data.gross_margin)!)">
        <span class="metric-label">{{ t('metrics.gm.label') }}</span>
        <span class="metric-value">{{ pct(data.gross_margin) }}</span>
        <span class="metric-desc">Gross margin (TTM)</span>
        <span v-if="active !== `${language}:gm`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="pct(data.net_margin)" data-key="nm" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:nm` }" :title="t('metrics.clickForAi')" @click="explain('nm', pct(data.net_margin)!)">
        <span class="metric-label">{{ t('metrics.nm.label') }}</span>
        <span class="metric-value">{{ pct(data.net_margin) }}</span>
        <span class="metric-desc">Net margin (TTM)</span>
        <span v-if="active !== `${language}:nm`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="pct(data.roe)" data-key="roe" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:roe` }" :title="t('metrics.clickForAi')" @click="explain('roe', pct(data.roe)!)">
        <span class="metric-label">ROE</span>
        <span class="metric-value">{{ pct(data.roe) }}</span>
        <span class="metric-desc">{{ t('metrics.roe.desc') }}</span>
        <span v-if="active !== `${language}:roe`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="pct(data.revenue_growth)" data-key="rg" class="metric-card metric-card--clickable" :class="{ 'metric-card--active': active === `${language}:rg` }" :title="t('metrics.clickForAi')" @click="explain('rg', pct(data.revenue_growth)!)">
        <span class="metric-label">{{ t('metrics.rg.label') }}</span>
        <span class="metric-value" :class="data.revenue_growth! >= 0 ? 'pos' : 'neg'">
          {{ data.revenue_growth! >= 0 ? '+' : '' }}{{ pct(data.revenue_growth) }}
        </span>
        <span class="metric-desc">YoY (TTM)</span>
        <span v-if="active !== `${language}:rg`" class="metric-hint">{{ t('metrics.hint') }}</span>
      </div>

      <div v-if="num(data.week_52_high)" class="metric-card">
        <span class="metric-label">{{ t('metrics.high52.label') }}</span>
        <span class="metric-value">${{ num(data.week_52_high) }}</span>
        <span class="metric-desc">{{ t('metrics.high52.desc') }}</span>
      </div>

      <div v-if="num(data.week_52_low)" class="metric-card">
        <span class="metric-label">{{ t('metrics.low52.label') }}</span>
        <span class="metric-value">${{ num(data.week_52_low) }}</span>
        <span class="metric-desc">{{ t('metrics.low52.desc') }}</span>
      </div>

    </div>

    <div v-if="active" class="metric-explanation-panel">
      <div class="metric-explanation-arrow" :style="{ left: arrowLeft + 'px' }"></div>
      <div class="metric-explanation-header">
        <span class="metric-explanation-title">{{ activeLabel }}</span>
        <button class="metric-explanation-close" @click="active = null; activeLabel = ''">✕</button>
      </div>
      <p v-if="loading" class="metric-loading">{{ t('metrics.loadingExplanation') }}</p>
      <p v-else>{{ explanations[active] }}</p>
    </div>
  </div>
</template>
