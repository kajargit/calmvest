<script setup lang="ts">
import { t } from '../i18n'
import { ref, watch } from 'vue'
import type { IPOEvent } from '../types'
import { describeIPO } from '../api'
import { fmtDate } from '../utils'
import HelpPopover from './HelpPopover.vue'

const props = defineProps<{ ipo: IPOEvent }>()

const description = ref('')
const loading = ref(false)

watch(() => props.ipo, async () => {
  description.value = ''
  loading.value = true
  try {
    const data = await describeIPO(props.ipo.name, props.ipo.symbol ?? undefined, props.ipo.exchange ?? undefined)
    description.value = data.description
  } finally {
    loading.value = false
  }
}, { immediate: true })

function fmtValue(v?: number) {
  if (v == null) return null
  if (v >= 1e9) return `$${(v / 1e9).toFixed(1)}B`
  if (v >= 1e6) return `$${(v / 1e6).toFixed(0)}M`
  return `$${v.toFixed(0)}`
}

function fmtShares(v?: number) {
  if (v == null) return null
  if (v >= 1e6) return `${(v / 1e6).toFixed(1)}M`
  if (v >= 1e3) return `${(v / 1e3).toFixed(0)}K`
  return `${v}`
}

function statusLabel(s?: string) {
  if (s === 'expected' || s === 'priced' || s === 'filed' || s === 'withdrawn') return t(`calendars.ipoStatus.${s}`)
  return s ?? ''
}

function statusClass(s?: string) {
  if (s === 'expected') return 'badge-upcoming'
  if (s === 'priced') return 'badge-priced'
  if (s === 'withdrawn') return 'badge-withdrawn'
  return ''
}
</script>

<template>
  <div class="panel ipo-detail">
    <div class="ipo-detail-header">
      <div class="ipo-detail-title">
        <h2 class="ipo-detail-name">{{ ipo.name }}</h2>
        <span v-if="ipo.symbol" class="ticker-badge">{{ ipo.symbol }}</span>
        <span v-if="ipo.status" :class="['ipo-status', statusClass(ipo.status)]">{{ statusLabel(ipo.status) }}</span>
      </div>
      <div class="ipo-detail-sub">
        <span v-if="ipo.exchange">{{ ipo.exchange }}</span>
        <span>{{ t('calendars.ipoDate') }} <strong>{{ fmtDate(ipo.date) }}</strong></span>
      </div>
    </div>

    <div class="ipo-detail-metrics">
      <div v-if="ipo.price" class="ipo-metric">
        <span class="ipo-metric-label">{{ t('calendars.priceRange') }} <HelpPopover :text="t('calendars.priceRangeHelp')" /></span>
        <span class="ipo-metric-val">${{ ipo.price }}</span>
      </div>
      <div v-if="fmtShares(ipo.shares)" class="ipo-metric">
        <span class="ipo-metric-label">{{ t('calendars.offeredShares') }} <HelpPopover :text="t('calendars.offeredSharesHelp')" /></span>
        <span class="ipo-metric-val">{{ fmtShares(ipo.shares) }}</span>
      </div>
      <div v-if="fmtValue(ipo.total_value)" class="ipo-metric">
        <span class="ipo-metric-label">{{ t('calendars.totalValue') }} <HelpPopover :text="t('calendars.totalValueHelp')" /></span>
        <span class="ipo-metric-val">{{ fmtValue(ipo.total_value) }}</span>
      </div>
    </div>

    <div class="panel">
      <h3 class="panel-title">{{ t('calendars.aiOverview') }}</h3>
      <div v-if="loading" class="loading">{{ t('calendars.loadingAnalysis') }}</div>
      <div v-else-if="description" class="ipo-ai-description">{{ description }}</div>
    </div>
  </div>
</template>
