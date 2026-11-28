<script setup lang="ts">
import { t } from '../i18n'
import type { EarningsEvent } from '../types'
import HelpPopover from './HelpPopover.vue'
import { fmtDate } from '../utils'

defineProps<{ data: EarningsEvent[] }>()

const today = new Date().toISOString().slice(0, 10)

function hourLabel(hour?: string) {
  if (hour === 'bmo') return t('stockView.beforeOpen')
  if (hour === 'amc') return t('stockView.afterClose')
  return null
}

function surprise(actual?: number, estimate?: number) {
  if (actual == null || estimate == null || estimate === 0) return null
  return ((actual - estimate) / Math.abs(estimate)) * 100
}

function fmt(n?: number) {
  return n != null ? n.toFixed(2) : '—'
}

function fmtRev(n?: number) {
  if (n == null) return '—'
  if (n >= 1e9) return `$${(n / 1e9).toFixed(1)}B`
  if (n >= 1e6) return `$${(n / 1e6).toFixed(0)}M`
  return `$${n.toFixed(0)}`
}
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('stockView.earningsTitle') }} <HelpPopover :text="t('stockView.earningsHelp')" /></h3>
    <p v-if="!data.length" class="empty-insider">{{ t('stockView.noData') }}</p>
    <table v-else class="insider-table">
      <thead>
        <tr>
          <th>{{ t('stockView.date') }}</th>
          <th>{{ t('stockView.quarter') }}</th>
          <th>{{ t('stockView.epsEstimate') }}</th>
          <th>{{ t('stockView.epsActual') }}</th>
          <th>{{ t('stockView.surprise') }}</th>
          <th>{{ t('stockView.revenueEstimate') }}</th>
          <th>{{ t('stockView.revenueActual') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(e, i) in data" :key="i" :class="{ 'upcoming-row': e.date >= today }">
          <td>
            <span v-if="e.date >= today" class="upcoming-badge">{{ t('stockView.upcoming') }}</span>
            {{ fmtDate(e.date) }}
            <div v-if="hourLabel(e.hour)" class="earnings-hour">{{ hourLabel(e.hour) }}</div>
          </td>
          <td class="insider-date">{{ e.year }} Q{{ e.quarter }}</td>
          <td>{{ fmt(e.eps_estimate) }}</td>
          <td :class="e.eps_actual != null && e.eps_estimate != null ? (e.eps_actual >= e.eps_estimate ? 'pos' : 'neg') : ''">
            {{ fmt(e.eps_actual) }}
          </td>
          <td>
            <span v-if="surprise(e.eps_actual, e.eps_estimate) != null"
              :class="surprise(e.eps_actual, e.eps_estimate)! >= 0 ? 'pos' : 'neg'">
              {{ surprise(e.eps_actual, e.eps_estimate)! >= 0 ? '+' : '' }}{{ surprise(e.eps_actual, e.eps_estimate)!.toFixed(1) }}%
            </span>
            <span v-else>—</span>
          </td>
          <td class="insider-date">{{ fmtRev(e.revenue_estimate) }}</td>
          <td :class="e.revenue_actual != null && e.revenue_estimate != null ? (e.revenue_actual >= e.revenue_estimate ? 'pos' : 'neg') : ''">
            {{ fmtRev(e.revenue_actual) }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
