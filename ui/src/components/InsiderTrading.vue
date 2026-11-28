<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import type { InsiderTransaction } from '../types'
import HelpPopover from './HelpPopover.vue'
import { fmtDate } from '../utils'

defineProps<{ data: InsiderTransaction[] }>()

function formatShares(n: number) {
  return Math.abs(n).toLocaleString(intlLocale.value)
}
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('stockView.insiderTitle') }} <HelpPopover :text="t('stockView.insiderHelp')" /></h3>
    <p v-if="!data.length" class="empty-insider">{{ t('stockView.noInsider') }}</p>
    <table v-else class="insider-table">
      <thead>
        <tr>
          <th>{{ t('stockView.name') }}</th>
          <th>{{ t('stockView.date') }}</th>
          <th>{{ t('stockView.transaction') }}</th>
          <th>{{ t('stockView.shares') }}</th>
          <th>{{ t('stockView.price') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(tx, i) in data" :key="i">
          <td class="insider-name">{{ tx.name }}</td>
          <td class="insider-date">{{ fmtDate(tx.transaction_date) }}</td>
          <td>
            <span :class="['tx-badge', tx.transaction_code === 'P' ? 'buy' : 'sell']">
              {{ tx.transaction_code === 'P' ? t('stockView.buy') : t('stockView.sell') }}
            </span>
          </td>
          <td :class="tx.transaction_code === 'P' ? 'pos' : 'neg'">
            {{ tx.transaction_code === 'P' ? '+' : '-' }}{{ formatShares(tx.change) }}
          </td>
          <td class="insider-price">
            {{ tx.transaction_price ? `$${tx.transaction_price.toFixed(2)}` : '—' }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
