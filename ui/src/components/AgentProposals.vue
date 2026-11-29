<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import type { AgentOrder, AgentProposal, ProposalStatus } from '../types'
import { confirmAgentProposal, getAgentAutomation, getAgentProposals, rejectAgentProposal, runAgentProposal } from '../api'
import { apiErrorMessage, fmtLimit } from '../agentLimits'
import { fmtPrice, orderStatus } from '../agentOrders'
import { messageText } from '../serverMessages'
import PasswordInput from './PasswordInput.vue'
import { useTradingMode } from '../composables/useTradingMode'

const STATUS_TONES: Record<ProposalStatus, string> = {
  pending: 'pending',
  blocked: 'error',
  rejected: 'warn',
  expired: 'warn',
  confirmed: 'ok',
}

const proposals = ref<AgentProposal[]>([])
const loading = ref(true)
const running = ref(false)
const rejecting = ref(false)
const confirming = ref(false)
const lastOrder = ref<AgentOrder | null>(null)
const error = ref('')
const actionError = ref('')
const marketClosed = ref(false)
const autoProposals = ref<boolean | null>(null)
const confirmPassword = ref('')
const { mode } = useTradingMode()
const isLive = computed(() => mode.value === 'live')

const pending = computed(() => proposals.value.find(p => p.status === 'pending') ?? null)
const SCHEDULE_DAYS = 7
function triggerLabel(trigger: string) {
  return trigger === 'manual' || trigger === 'schedule' ? t(`proposals.triggers.${trigger}`) : trigger
}

const nextAuto = computed(() => {
  const latest = proposals.value[0]
  if (!latest) return t('proposals.nextFirst')
  const next = new Date(new Date(`${latest.created_at}Z`).getTime() + SCHEDULE_DAYS * 86_400_000)
  if (next.getTime() <= Date.now()) return t('proposals.nextAny')
  const when = next.toLocaleString(intlLocale.value, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
  return t('proposals.nextAt', { when })
})

const latestBlocked = computed(() => {
  const latest = proposals.value[0]
  return latest?.status === 'blocked' ? latest : null
})

function blockedByClosedMarket(e: unknown) {
  if (!axios.isAxiosError(e)) return false
  const detail = e.response?.data?.detail
  return detail?.code === 'confirm_blocked'
    && (detail.params?.violations ?? []).some((v: { code: string }) => v.code === 'market_closed')
}

async function loadAutomation() {
  try {
    autoProposals.value = (await getAgentAutomation()).auto_proposals
  } catch {
    autoProposals.value = null
  }
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    proposals.value = await getAgentProposals()
  } catch (e) {
    error.value = apiErrorMessage(e, 'proposals.loadFailed')
  } finally {
    loading.value = false
  }
}

async function run() {
  running.value = true
  error.value = ''
  actionError.value = ''
  marketClosed.value = false
  lastOrder.value = null
  try {
    const created = await runAgentProposal()
    proposals.value = [created, ...proposals.value]
  } catch (e) {
    error.value = apiErrorMessage(e, 'proposals.runFailed')
  } finally {
    running.value = false
  }
}

async function confirm(proposal: AgentProposal) {
  confirming.value = true
  actionError.value = ''
  marketClosed.value = false
  try {
    lastOrder.value = await confirmAgentProposal(proposal.id, isLive.value ? confirmPassword.value : undefined)
    confirmPassword.value = ''
  } catch (e) {
    actionError.value = apiErrorMessage(e, 'proposals.confirmFailed')
    marketClosed.value = blockedByClosedMarket(e)
  } finally {
    confirming.value = false
    await load()
  }
}

async function reject(proposal: AgentProposal) {
  rejecting.value = true
  actionError.value = ''
  marketClosed.value = false
  try {
    const updated = await rejectAgentProposal(proposal.id)
    proposals.value = proposals.value.map(p => (p.id === updated.id ? updated : p))
  } catch (e) {
    actionError.value = apiErrorMessage(e, 'proposals.rejectFailed')
    await load()
  } finally {
    rejecting.value = false
  }
}

function fmtEur(n: number) {
  return fmtLimit(Math.round(n * 100) / 100, '€')
}

function fmtWhen(iso: string) {
  return new Date(`${iso}Z`).toLocaleString(intlLocale.value, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

function trade(p: AgentProposal) {
  if (!p.symbol || p.quantity === null || p.limit_price === null) return '–'
  return t('proposals.trade', { symbol: p.symbol, quantity: p.quantity, price: fmtPrice(p.limit_price, p.currency) })
}

function note(p: AgentProposal) {
  return p.violations.length ? p.violations.map(messageText).join('; ') : p.reason ? messageText(p.reason) : ''
}

onMounted(() => {
  load()
  loadAutomation()
})
</script>

<template>
  <div class="panel agent-proposals">
    <div class="agent-proposals-head">
      <div class="agent-limits-head">
        <h3 class="panel-title">{{ t('proposals.title') }}</h3>
        <span class="dash-muted">{{ t('proposals.intro') }}</span>
        <span v-if="!loading && autoProposals" class="dash-muted">{{ t('proposals.schedule', { next: nextAuto }) }}</span>
        <span v-else-if="!loading && autoProposals === false" class="dash-muted">{{ t('proposals.autoOff') }}</span>
      </div>
      <button class="btn-primary" :disabled="running || !!pending || loading" @click="run">
        {{ running ? t('proposals.calculating') : t('proposals.runNow') }}
      </button>
    </div>
    <p v-if="error" class="error-text">{{ error }}</p>
    <p v-if="actionError && !pending && !loading" class="error-text" role="alert">{{ actionError }}</p>
    <p v-if="lastOrder" class="agent-proposal-sent">
      {{ t('proposals.orderSent', { quantity: lastOrder.quantity, symbol: lastOrder.symbol, price: fmtPrice(lastOrder.limit_price, lastOrder.currency) }) }}
      {{ orderStatus(lastOrder.status).label }}<template v-if="lastOrder.message"> · {{ lastOrder.message }}</template>.
      {{ t('proposals.seeOrders') }}
    </p>

    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <template v-else>
      <div v-if="pending" class="agent-proposal-card">
        <div class="agent-proposal-title">
          <strong>{{ t('proposals.buy', { quantity: pending.quantity ?? 0, symbol: pending.symbol ?? '' }) }}</strong>
          <span class="dash-muted">{{ t('proposals.limitAndLast', { limit: fmtPrice(pending.limit_price ?? 0, pending.currency), last: fmtPrice(pending.last_price ?? 0, pending.currency) }) }}</span>
          <span :class="['status-pill', `status-pill--${STATUS_TONES.pending}`]"><span class="status-pill-dot"></span>{{ t('proposals.status.pending') }}</span>
        </div>
        <p class="agent-proposal-amount">≈ {{ fmtEur(pending.amount_eur ?? 0) }}<span v-if="pending.primary_exchange" class="dash-muted"> · {{ pending.primary_exchange }}</span></p>
        <p v-if="pending.reason" class="agent-connection-text">{{ messageText(pending.reason) }}</p>
        <p v-if="pending.skipped.length" class="agent-proposal-skipped">
          {{ t('proposals.skipped') }}
          <span v-for="s in pending.skipped" :key="s.symbol">{{ t('proposals.skippedItem', { symbol: s.symbol, price: fmtPrice(s.limit_price, s.currency), gap: fmtEur(s.gap_eur) }) }}</span>
        </p>
        <p class="agent-proposal-check">{{ isLive ? t('proposals.riskOkLive') : t('proposals.riskOk') }}</p>
        <div class="agent-proposal-actions">
          <label v-if="isLive" class="agent-limit-field agent-limit-password">
            <span class="agent-limit-label">{{ t('agent.password') }}</span>
            <PasswordInput v-model="confirmPassword" autocomplete="current-password" />
          </label>
          <button class="btn-primary" :disabled="confirming || rejecting || (isLive && !confirmPassword)" @click="confirm(pending)">
            {{ confirming ? t('proposals.sending') : t('proposals.confirm') }}
          </button>
          <button class="btn-secondary-sm" :disabled="confirming || rejecting" @click="reject(pending)">{{ t('proposals.reject') }}</button>
          <span class="dash-muted">{{ t('proposals.expires', { when: fmtWhen(pending.expires_at) }) }}</span>
        </div>
        <div v-if="actionError" class="agent-proposal-error" role="alert">
          <p class="error-text">{{ actionError }}</p>
          <p v-if="marketClosed" class="agent-limit-hint">{{ t('proposals.marketClosedHint') }}</p>
        </div>
      </div>

      <div v-else-if="latestBlocked" class="agent-proposal-card agent-proposal-card--blocked">
        <div class="agent-proposal-title">
          <strong>{{ t('proposals.notMade') }}</strong>
          <span class="dash-muted">{{ fmtWhen(latestBlocked.created_at) }}</span>
        </div>
        <ul class="agent-proposal-violations">
          <li v-for="(v, i) in latestBlocked.violations" :key="i">{{ messageText(v) }}</li>
        </ul>
        <p v-if="latestBlocked.skipped.length" class="agent-proposal-skipped">
          {{ t('proposals.skipped') }}
          <span v-for="s in latestBlocked.skipped" :key="s.symbol">{{ t('proposals.skippedItem', { symbol: s.symbol, price: fmtPrice(s.limit_price, s.currency), gap: fmtEur(s.gap_eur) }) }}</span>
        </p>
      </div>

      <p v-else class="empty-insider">{{ t('proposals.noPending') }}</p>

      <template v-if="proposals.length">
        <h4 class="portfolio-form-title metals-section-title">{{ t('proposals.history') }}</h4>
        <table class="insider-table portfolio-table">
          <thead>
            <tr>
              <th>{{ t('proposals.time') }}</th>
              <th>{{ t('proposals.state') }}</th>
              <th>{{ t('proposals.tradeColumn') }}</th>
              <th>{{ t('proposals.amount') }}</th>
              <th>{{ t('proposals.note') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in proposals" :key="p.id">
              <td class="agent-audit-when">{{ fmtWhen(p.created_at) }}<span class="agent-proposal-trigger">{{ triggerLabel(p.trigger) }}</span></td>
              <td><span :class="['status-pill', `status-pill--${STATUS_TONES[p.status]}`]"><span class="status-pill-dot"></span>{{ t(`proposals.status.${p.status}`) }}</span></td>
              <td>{{ trade(p) }}</td>
              <td>{{ p.amount_eur !== null ? fmtEur(p.amount_eur) : '–' }}</td>
              <td class="agent-proposal-note">{{ note(p) }}</td>
            </tr>
          </tbody>
        </table>
      </template>
    </template>
  </div>
</template>
