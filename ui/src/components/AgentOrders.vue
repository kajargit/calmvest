<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import { ref, onMounted } from 'vue'
import { useTradingMode } from '../composables/useTradingMode'
import type { AgentOrder } from '../types'
import { getAgentOrders, refreshAgentOrders } from '../api'
import { apiErrorMessage, fmtLimit } from '../agentLimits'
import { fmtPrice, orderStatus } from '../agentOrders'

const { mode } = useTradingMode()
const orders = ref<AgentOrder[]>([])
const loading = ref(true)
const refreshing = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    orders.value = await getAgentOrders()
  } catch (e) {
    error.value = apiErrorMessage(e, 'orders.loadFailed')
  } finally {
    loading.value = false
  }
}

async function refresh() {
  refreshing.value = true
  error.value = ''
  try {
    orders.value = await refreshAgentOrders()
  } catch (e) {
    error.value = apiErrorMessage(e, 'orders.refreshFailed')
  } finally {
    refreshing.value = false
  }
}

function fmtWhen(iso: string) {
  return new Date(`${iso}Z`).toLocaleString(intlLocale.value, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
</script>

<template>
  <div class="panel agent-proposals">
    <div class="agent-proposals-head">
      <div class="agent-limits-head">
        <h3 class="panel-title">{{ t('orders.title') }}</h3>
        <span class="dash-muted">{{ mode === 'live' ? t('orders.introLive') : t('orders.intro') }}</span>
      </div>
      <button class="btn-primary" :disabled="refreshing || loading" @click="refresh">
        {{ refreshing ? t('orders.refreshing') : t('orders.refresh') }}
      </button>
    </div>
    <p v-if="error" class="error-text">{{ error }}</p>

    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <p v-else-if="!orders.length" class="empty-insider">{{ t('orders.empty') }}</p>
    <table v-else class="insider-table portfolio-table">
      <thead>
        <tr>
          <th>{{ t('orders.time') }}</th>
          <th>{{ t('orders.state') }}</th>
          <th>{{ t('orders.trade') }}</th>
          <th>{{ t('orders.filled') }}</th>
          <th>{{ t('orders.amount') }}</th>
          <th>{{ t('orders.note') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="o in orders" :key="o.id">
          <td class="agent-audit-when">{{ fmtWhen(o.created_at) }}</td>
          <td>
            <span :class="['status-pill', `status-pill--${orderStatus(o.status).tone}`]">
              <span class="status-pill-dot"></span>{{ orderStatus(o.status).label }}
            </span>
          </td>
          <td>{{ t('orders.tradeText', { symbol: o.symbol, quantity: o.quantity, price: fmtPrice(o.limit_price, o.currency) }) }}</td>
          <td>{{ o.filled_quantity }} / {{ o.quantity }}<template v-if="o.avg_fill_price !== null"> · {{ fmtPrice(o.avg_fill_price, o.currency) }}</template></td>
          <td>{{ fmtLimit(Math.round(o.amount_eur * 100) / 100, '€') }}</td>
          <td class="agent-proposal-note">{{ o.message || '–' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
