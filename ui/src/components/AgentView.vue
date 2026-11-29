<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import type { AgentSettings, AppView } from '../types'
import { getAgentSettings, setKillSwitch } from '../api'
import { apiErrorMessage } from '../agentLimits'
import AgentLimits from './AgentLimits.vue'
import AgentStrategy from './AgentStrategy.vue'
import AgentProposals from './AgentProposals.vue'
import AgentOrders from './AgentOrders.vue'
import AgentAuditLog from './AgentAuditLog.vue'
import PasswordInput from './PasswordInput.vue'
import BrokerConnectionStatus from './BrokerConnectionStatus.vue'
import TradingModeBadge from './TradingModeBadge.vue'
import { useBrokerStatus } from '../composables/useBrokerStatus'
import { useTradingMode } from '../composables/useTradingMode'

const emit = defineEmits<{ select: [view: AppView] }>()

type AgentTab = 'overview' | 'proposals' | 'orders' | 'strategy' | 'limits' | 'log'

const TABS: AgentTab[] = ['overview', 'proposals', 'orders', 'strategy', 'limits', 'log']

const tab = ref<AgentTab>('overview')
const { state, account, checkedAt, load } = useBrokerStatus()
const { mode } = useTradingMode()

const settings = ref<AgentSettings | null>(null)
const settingsError = ref('')
const releasing = ref(false)
const releasePassword = ref('')
const killSwitchBusy = ref(false)
const killSwitchError = ref('')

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

function startRelease() {
  tab.value = 'overview'
  releasing.value = true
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

onMounted(() => {
  load()
  loadSettings()
})
</script>

<template>
  <div class="portfolio-view agent-view">
    <PageHeader :title="t('agent.title')" icon="bot" :description="t('agent.description')">
      <template #meta>
        <TradingModeBadge v-if="mode" :mode="mode" />
        <span v-if="settings" :class="['status-pill', settings.kill_switch ? 'status-pill--error' : 'status-pill--ok']">
          <span class="status-pill-dot"></span>{{ settings.kill_switch ? t('agent.stopped') : t('agent.active') }}
        </span>
      </template>
      <button v-if="settings && !settings.kill_switch" class="btn-danger" :disabled="killSwitchBusy" @click="changeKillSwitch(true)">
        {{ t('agent.stopShort') }}
      </button>
      <button v-else-if="settings && !releasing" class="btn-secondary-sm" @click="startRelease">{{ t('agent.releaseEllipsis') }}</button>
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
    <p v-if="killSwitchError && tab !== 'overview'" class="error-text agent-settings-error">{{ killSwitchError }}</p>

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
            <PasswordInput v-model="releasePassword" autocomplete="current-password" />
          </label>
          <button class="btn-primary" type="submit" :disabled="!releasePassword || killSwitchBusy">{{ t('agent.release') }}</button>
          <button class="btn-secondary-sm" type="button" @click="cancelRelease">{{ t('shared.cancel') }}</button>
        </form>
        <p v-if="killSwitchError" class="error-text">{{ killSwitchError }}</p>
      </div>

      <div class="panel agent-connection">
        <BrokerConnectionStatus :title="t('agent.connection')" :state="state" :account="account" :checked-at="checkedAt" />
        <button v-if="state !== 'loading'" class="btn-secondary-sm agent-connection-settings" @click="emit('select', 'settings')">
          {{ state === 'not-configured' ? t('agent.connectInSettings') : t('agent.changeInSettings') }}
        </button>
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
