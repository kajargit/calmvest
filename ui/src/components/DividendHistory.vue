<script setup lang="ts">
import { t } from '../i18n'
import type { Dividend } from '../types'
import HelpPopover from './HelpPopover.vue'
import { fmtDate } from '../utils'

defineProps<{ data: Dividend[] }>()

const today = new Date().toISOString().slice(0, 10)
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('stockView.dividendsTitle') }} <HelpPopover :text="t('stockView.dividendsHelp')" /></h3>
    <p v-if="!data.length" class="empty-insider">{{ t('stockView.noDividends') }}</p>
    <table v-else class="insider-table">
      <thead>
        <tr>
          <th>Ex-date</th>
          <th>{{ t('stockView.payDate') }}</th>
          <th>{{ t('stockView.amount') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(d, i) in data" :key="i" :class="{ 'upcoming-row': d.ex_date >= today }">
          <td>
            <span v-if="d.ex_date >= today" class="upcoming-badge">{{ t('stockView.upcoming') }}</span>
            {{ fmtDate(d.ex_date) }}
          </td>
          <td class="insider-date">{{ fmtDate(d.pay_date) }}</td>
          <td class="div-amount">${{ d.amount.toFixed(4) }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
