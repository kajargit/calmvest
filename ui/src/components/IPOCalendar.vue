<script setup lang="ts">
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import type { IPOEvent } from '../types'
import { getIPOCalendar } from '../api'
import { fmtDate } from '../utils'

const emit = defineEmits<{ select: [ipo: IPOEvent] }>()

const ipos = ref<IPOEvent[]>([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try { ipos.value = await getIPOCalendar() } finally { loading.value = false }
})

function fmtValue(v?: number) {
  if (v == null) return '—'
  if (v >= 1e9) return `$${(v / 1e9).toFixed(1)}B`
  if (v >= 1e6) return `$${(v / 1e6).toFixed(0)}M`
  return `$${v.toFixed(0)}`
}

function fmtShares(v?: number) {
  if (v == null) return '—'
  if (v >= 1e6) return `${(v / 1e6).toFixed(1)}M`
  if (v >= 1e3) return `${(v / 1e3).toFixed(0)}K`
  return `${v}`
}

function statusLabel(s?: string) {
  if (s === 'expected' || s === 'priced' || s === 'filed' || s === 'withdrawn') return t(`calendars.ipoStatus.${s}`)
  return s ?? '—'
}

function statusClass(s?: string) {
  if (s === 'expected') return 'badge-upcoming'
  if (s === 'priced') return 'badge-priced'
  if (s === 'withdrawn') return 'badge-withdrawn'
  return ''
}
</script>

<template>
  <div class="ipo-view">
    <PageHeader :title="t('calendars.ipoTitle')" icon="calendar" :description="t('calendars.ipoDescription')" />
    <div class="panel">
    <div v-if="loading" class="loading">{{ t('shared.loading') }}</div>
    <p v-else-if="!ipos.length" class="empty-insider">{{ t('calendars.noIpos') }}</p>
    <table v-else class="insider-table ipo-table">
      <thead>
        <tr>
          <th>{{ t('calendars.company') }}</th>
          <th>Ticker</th>
          <th>{{ t('calendars.exchange') }}</th>
          <th>{{ t('calendars.date') }}</th>
          <th>{{ t('calendars.priceRange') }}</th>
          <th>{{ t('calendars.shares') }}</th>
          <th>{{ t('calendars.totalValue') }}</th>
          <th>{{ t('calendars.status') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="(ipo, i) in ipos"
          :key="i"
          class="ipo-table-row"
          @click="emit('select', ipo)"
        >
          <td class="ipo-table-name">{{ ipo.name }}</td>
          <td><span v-if="ipo.symbol" class="ticker-badge ticker-badge--sm">{{ ipo.symbol }}</span><span v-else>—</span></td>
          <td class="insider-date">{{ ipo.exchange ?? '—' }}</td>
          <td class="insider-date">{{ fmtDate(ipo.date) }}</td>
          <td>{{ ipo.price ? `$${ipo.price}` : '—' }}</td>
          <td class="insider-date">{{ fmtShares(ipo.shares) }}</td>
          <td class="insider-date">{{ fmtValue(ipo.total_value) }}</td>
          <td><span v-if="ipo.status" :class="['ipo-status', statusClass(ipo.status)]">{{ statusLabel(ipo.status) }}</span></td>
        </tr>
      </tbody>
    </table>
    </div>
  </div>
</template>
