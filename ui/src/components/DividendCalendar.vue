<script setup lang="ts">
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import type { Dividend } from '../types'
import { getWatchlistDividends } from '../api'
import { fmtDate } from '../utils'

const dividends = ref<Dividend[]>([])
const loading = ref(false)
const today = new Date().toISOString().slice(0, 10)

onMounted(async () => {
  loading.value = true
  try { dividends.value = await getWatchlistDividends() } finally { loading.value = false }
})
</script>

<template>
  <div class="dividends-view">
    <PageHeader :title="t('calendars.dividendsTitle')" icon="calendar" :description="t('calendars.dividendsDescription')" />
    <div class="panel">
    <div v-if="loading" class="loading">{{ t('shared.loading') }}</div>
    <p v-else-if="!dividends.length" class="empty-insider">{{ t('calendars.noDividends') }}</p>
    <table v-else class="insider-table">
      <thead>
        <tr>
          <th>Ticker</th>
          <th>{{ t('calendars.exDate') }}</th>
          <th>{{ t('calendars.payDate') }}</th>
          <th>{{ t('calendars.amount') }}</th>
          <th>{{ t('calendars.currency') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(d, i) in dividends" :key="i" :class="{ 'upcoming-row': d.ex_date >= today }">
          <td><span class="watch-ticker">{{ d.ticker }}</span></td>
          <td>
            <span v-if="d.ex_date >= today" class="upcoming-badge">{{ t('calendars.upcoming') }}</span>
            {{ fmtDate(d.ex_date) }}
          </td>
          <td class="insider-date">{{ fmtDate(d.pay_date) }}</td>
          <td class="div-amount">${{ d.amount.toFixed(4) }}</td>
          <td class="insider-date">{{ d.currency ?? '—' }}</td>
        </tr>
      </tbody>
    </table>
    </div>
  </div>
</template>
