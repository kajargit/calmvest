<script setup lang="ts">
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import type { EarningsEvent } from '../types'
import { getWatchlistEarnings } from '../api'
import { fmtDate } from '../utils'

const earnings = ref<EarningsEvent[]>([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try { earnings.value = await getWatchlistEarnings() } finally { loading.value = false }
})

function hourLabel(hour?: string) {
  if (hour === 'bmo') return t('calendars.beforeOpen')
  if (hour === 'amc') return t('calendars.afterClose')
  return null
}
</script>

<template>
  <div class="earnings-view">
    <PageHeader :title="t('calendars.earningsTitle')" icon="calendar" :description="t('calendars.earningsDescription')" />
    <div class="panel">
    <div v-if="loading" class="loading">{{ t('shared.loading') }}</div>
    <p v-else-if="!earnings.length" class="empty-insider">{{ t('calendars.noEarnings') }}</p>
    <table v-else class="insider-table">
      <thead>
        <tr>
          <th>Ticker</th>
          <th>{{ t('calendars.date') }}</th>
          <th>{{ t('calendars.quarter') }}</th>
          <th>{{ t('calendars.time') }}</th>
          <th>{{ t('calendars.epsEstimate') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(e, i) in earnings" :key="i">
          <td><span class="watch-ticker">{{ e.ticker }}</span></td>
          <td>
            <span class="upcoming-badge">{{ t('calendars.upcoming') }}</span>
            {{ fmtDate(e.date) }}
          </td>
          <td class="insider-date">{{ e.year }} Q{{ e.quarter }}</td>
          <td class="insider-date">{{ hourLabel(e.hour) ?? '—' }}</td>
          <td>{{ e.eps_estimate != null ? e.eps_estimate.toFixed(2) : '—' }}</td>
        </tr>
      </tbody>
    </table>
    </div>
  </div>
</template>
