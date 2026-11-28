<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import SettingsApiKeys from './SettingsApiKeys.vue'
import SettingsAuditLog from './SettingsAuditLog.vue'
import AgentBrokerConnection from './AgentBrokerConnection.vue'
import BrokerConnectionStatus from './BrokerConnectionStatus.vue'
import { useBrokerStatus } from '../composables/useBrokerStatus'
import { getAgentAutomation, updateAgentAutomation } from '../api'
import { apiErrorMessage } from '../agentLimits'

const autoProposals = ref<boolean | null>(null)
const automationBusy = ref(false)
const automationError = ref('')
const auditLog = ref<InstanceType<typeof SettingsAuditLog> | null>(null)
const broker = useBrokerStatus()
const { state: brokerState, account: brokerAccount, checkedAt: brokerCheckedAt, mode: brokerMode } = broker

function onBrokerSaved() {
  broker.load()
  auditLog.value?.load()
}

async function loadAutomation() {
  automationError.value = ''
  try {
    autoProposals.value = (await getAgentAutomation()).auto_proposals
  } catch (e) {
    automationError.value = apiErrorMessage(e, 'settings.agent.loadFailed')
  }
}

async function toggleAutoProposals(enabled: boolean) {
  automationBusy.value = true
  automationError.value = ''
  try {
    autoProposals.value = (await updateAgentAutomation({ auto_proposals: enabled })).auto_proposals
    auditLog.value?.load()
  } catch (e) {
    automationError.value = apiErrorMessage(e, 'settings.agent.saveFailed')
  } finally {
    automationBusy.value = false
  }
}

onMounted(() => {
  loadAutomation()
  broker.load()
  broker.loadMode()
})
</script>

<template>
  <div class="portfolio-view settings-view">
    <PageHeader :title="t('settings.title')" icon="settings" :description="t('settings.description')" />

    <SettingsApiKeys @changed="auditLog?.load()" />

    <div class="panel agent-connection">
      <BrokerConnectionStatus
        :title="t('settings.broker.title')" :state="brokerState" :account="brokerAccount" :checked-at="brokerCheckedAt"
      />
      <AgentBrokerConnection
        v-if="brokerState !== 'loading'"
        :key="brokerState === 'not-configured' ? 'new' : 'edit'"
        :configured="brokerState !== 'not-configured'"
        :mode="brokerMode"
        @saved="onBrokerSaved"
      />
    </div>

    <div class="panel">
      <div class="agent-limits-head">
        <h3 class="panel-title">{{ t('settings.agent.title') }}</h3>
      </div>
      <label v-if="autoProposals !== null" class="settings-toggle">
        <input
          type="checkbox"
          :checked="autoProposals"
          :disabled="automationBusy"
          @change="toggleAutoProposals(($event.target as HTMLInputElement).checked)"
        />
        <span class="settings-toggle-text">
          <span class="agent-limit-label">{{ t('settings.agent.autoProposals') }}</span>
          <span class="agent-limit-hint">{{ t('settings.agent.autoProposalsHint') }}</span>
        </span>
      </label>
      <p v-if="automationError" class="error-text">{{ automationError }}</p>
    </div>

    <SettingsAuditLog ref="auditLog" />
  </div>
</template>
