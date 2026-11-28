<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import axios from 'axios'
import type { AgentSettings, BrokerAccount } from '../types'
import { getAgentSettings, getBrokerAccount, setKillSwitch } from '../api'
import { apiErrorMessage } from '../agentLimits'
import AgentLimits from './AgentLimits.vue'
import AgentStrategy from './AgentStrategy.vue'
import AgentProposals from './AgentProposals.vue'
import AgentOrders from './AgentOrders.vue'
import AgentAuditLog from './AgentAuditLog.vue'

type ConnectionState = 'loading' | 'connected' | 'not-configured' | 'unreachable' | 'wrong-account' | 'error'
type AgentTab = 'overview' | 'proposals' | 'orders' | 'strategy' | 'limits' | 'log'

const TABS: AgentTab[] = ['overview', 'proposals', 'orders', 'strategy', 'limits', 'log']

const ERROR_STATES: Record<number, ConnectionState> = {
  404: 'not-configured',
  503: 'unreachable',
  409: 'wrong-account',
}

const STATUS_TONES: Record<ConnectionState, string> = {
  'loading': 'pending',
  'connected': 'ok',
  'not-configured': 'warn',
  'unreachable': 'error',
  'wrong-account': 'error',
  'error': 'error',
}

const tab = ref<AgentTab>('overview')
const state = ref<ConnectionState>('loading')
const account = ref<BrokerAccount | null>(null)
const checkedAt = ref<Date | null>(null)

const settings = ref<AgentSettings | null>(null)
const settingsError = ref('')
const releasing = ref(false)
const releasePassword = ref('')
const killSwitchBusy = ref(false)
const killSwitchError = ref('')

async function load() {
  state.value = 'loading'
  try {
    account.value = await getBrokerAccount()
    state.value = 'connected'
  } catch (e) {
    account.value = null
    const status = axios.isAxiosError(e) ? e.response?.status : undefined
    state.value = (status && ERROR_STATES[status]) || 'error'
  } finally {
    checkedAt.value = new Date()
  }
}

async function loadSettings() {
  settingsError.value = ''
  try {
    settings.value = await getAgentSettings()
  } catch (e) {
    settingsError.value = apiErrorMessage(e, 'agent.settingsFailed')
  }
}

async function changeKillSwitch(active: boolean) {
  killSwitchBusy.value = true
  killSwitchError.value = ''
  try {
    settings.value = await setKillSwitch(active, active ? undefined : releasePassword.value)
    releasing.value = false
    releasePassword.value = ''
  } catch (e) {
    killSwitchError.value = apiErrorMessage(e, 'agent.killSwitchFailed')
  } finally {
    killSwitchBusy.value = false
  }
}

function cancelRelease() {
  releasing.value = false
  releasePassword.value = ''
  killSwitchError.value = ''
}

function fmt(n: number) {
  return n.toLocaleString(intlLocale.value, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function sortedEntries(values: Record<string, number>) {
  return Object.entries(values).sort(([a], [b]) => a.localeCompare(b))
}

function fmtTime(d: Date) {
  return d.toLocaleTimeString(intlLocale.value, { hour: '2-digit', minute: '2-digit' })
}

onMounted(() => {
  load()
  loadSettings()
})
</script>

<template>
  <div class="portfolio-view agent-view">
    <PageHeader :title="t('agent.title')" icon="bot" :description="t('agent.description')">
      <template #meta>
        <span v-if="account" class="agent-mode-badge">{{ account.mode.toUpperCase() }}</span>
        <span v-if="settings" :class="['status-pill', settings.kill_switch ? 'status-pill--error' : 'status-pill--ok']">
          <span class="status-pill-dot"></span>{{ settings.kill_switch ? t('agent.stopped') : t('agent.active') }}
        </span>
      </template>
      <button class="btn-primary" :disabled="state === 'loading'" @click="load">
        {{ state === 'loading' ? t('agent.checking') : t('shared.refresh') }}
      </button>
    </PageHeader>

    <nav class="page-tabs" :aria-label="t('agent.title')">
      <button
        v-for="id in TABS"
        :key="id"
        :class="['page-tab', { active: tab === id }]"
        :aria-pressed="tab === id"
        @click="tab = id"
      >{{ t(`agent.tabs.${id}`) }}</button>
    </nav>

    <p v-if="settingsError" class="error-text agent-settings-error">{{ settingsError }}</p>

    <template v-if="tab === 'overview'">
      <div v-if="settings" :class="['panel', 'agent-kill-switch', { 'agent-kill-switch--on': settings.kill_switch }]">
        <div class="agent-kill-switch-text">
          <span class="panel-title">{{ t('agent.killSwitch') }}</span>
          <span class="agent-connection-text">
            {{ settings.kill_switch ? t('agent.killSwitchOn') : t('agent.killSwitchOff') }}
          </span>
        </div>
        <template v-if="!settings.kill_switch">
          <button class="btn-danger" :disabled="killSwitchBusy" @click="changeKillSwitch(true)">{{ t('agent.stopNow') }}</button>
        </template>
        <template v-else-if="!releasing">
          <button class="btn-secondary-sm" @click="releasing = true">{{ t('agent.releaseEllipsis') }}</button>
        </template>
        <form v-else class="agent-release-form" @submit.prevent="changeKillSwitch(false)">
          <label class="agent-limit-field">
            <span class="agent-limit-label">{{ t('agent.password') }}</span>
            <input v-model="releasePassword" class="ticker-input" type="password" autocomplete="current-password" />
          </label>
          <button class="btn-primary" type="submit" :disabled="!releasePassword || killSwitchBusy">{{ t('agent.release') }}</button>
          <button class="btn-secondary-sm" type="button" @click="cancelRelease">{{ t('shared.cancel') }}</button>
        </form>
        <p v-if="killSwitchError" class="error-text">{{ killSwitchError }}</p>
      </div>

      <div class="panel agent-connection">
        <div class="agent-connection-head">
          <span class="panel-title">{{ t('agent.connection') }}</span>
          <span :class="['status-pill', `status-pill--${STATUS_TONES[state]}`]">
            <span class="status-pill-dot"></span>{{ t(`agent.status.${state}`) }}
          </span>
          <span v-if="checkedAt && state !== 'loading'" class="agent-checked-at">{{ t('agent.checkedAt', { time: fmtTime(checkedAt) }) }}</span>
        </div>

        <p v-if="state === 'loading'" class="loading">{{ t('agent.connectingGateway') }}</p>
        <template v-else-if="state === 'connected' && account">
          <p class="agent-connection-text">{{ t('agent.brokerAccount') }} <strong>{{ account.account }}</strong></p>
        </template>
        <p v-else-if="state === 'not-configured'" class="agent-connection-text">
          {{ t('agent.notConfigured') }} <code>manage.py broker-connect</code>.
        </p>
        <p v-else-if="state === 'unreachable'" class="error-text">
          {{ t('agent.unreachable') }}
        </p>
        <p v-else-if="state === 'wrong-account'" class="error-text">
          {{ t('agent.wrongAccount') }}
        </p>
        <p v-else class="error-text">{{ t('agent.accountFailed') }}</p>
      </div>

      <template v-if="state === 'connected' && account">
        <div class="panel">
          <div class="portfolio-summary">
            <div v-for="[currency, amount] in sortedEntries(account.net_liquidation)" :key="`nl-${currency}`" class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('agent.netLiquidation') }}</span>
              <span class="portfolio-stat-val">{{ fmt(amount) }} {{ currency }}</span>
            </div>
            <div v-for="[currency, amount] in sortedEntries(account.cash)" :key="`cash-${currency}`" class="portfolio-stat">
              <span class="portfolio-stat-label">{{ t('agent.cash') }}</span>
              <span class="portfolio-stat-val">{{ fmt(amount) }} {{ currency }}</span>
            </div>
          </div>
        </div>

        <div class="panel">
          <h4 class="portfolio-form-title metals-section-title">{{ t('agent.positions') }}</h4>
          <p v-if="!account.positions.length" class="empty-insider">{{ t('agent.noPositions') }}</p>
          <table v-else class="insider-table portfolio-table">
            <thead>
              <tr>
                <th>Ticker</th>
                <th>{{ t('agent.type') }}</th>
                <th>{{ t('agent.quantity') }}</th>
                <th>{{ t('agent.avgPrice') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="pos in account.positions" :key="`${pos.symbol}-${pos.sec_type}`">
                <td><strong>{{ pos.symbol }}</strong></td>
                <td>{{ pos.sec_type }}</td>
                <td>{{ pos.quantity }}</td>
                <td>{{ fmt(pos.avg_cost) }} {{ pos.currency }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </template>

    <AgentProposals v-else-if="tab === 'proposals'" />
    <AgentOrders v-else-if="tab === 'orders'" />
    <AgentStrategy v-else-if="tab === 'strategy' && settings" :settings="settings" />
    <AgentLimits v-else-if="tab === 'limits' && settings" :settings="settings" @saved="s => (settings = s)" />
    <AgentAuditLog v-else-if="tab === 'log'" />
  </div>
</template>
