<script setup lang="ts">
import { ref } from 'vue'
import { t } from '../i18n'
import type { BrokerConnection } from '../types'
import { getBrokerConnection, updateBrokerConnection } from '../api'
import { apiErrorMessage } from '../agentLimits'
import PasswordInput from './PasswordInput.vue'
import TradingModeBadge from './TradingModeBadge.vue'
import { useTradingMode } from '../composables/useTradingMode'

const props = defineProps<{ configured: boolean }>()
const { mode } = useTradingMode()
const emit = defineEmits<{ saved: [] }>()

const DEFAULTS: BrokerConnection = { host: 'host.docker.internal', port: 4002, client_id: 1, account_id: '' }

const open = ref(!props.configured)
const form = ref<BrokerConnection>({ ...DEFAULTS })
const password = ref('')
const busy = ref(false)
const error = ref('')

async function openForm() {
  error.value = ''
  busy.value = true
  try {
    form.value = await getBrokerConnection()
    open.value = true
  } catch (e) {
    error.value = apiErrorMessage(e, 'agent.broker.loadFailed')
  } finally {
    busy.value = false
  }
}

function cancel() {
  open.value = false
  password.value = ''
  error.value = ''
}

async function save() {
  busy.value = true
  error.value = ''
  try {
    await updateBrokerConnection({ ...form.value, host: form.value.host.trim(), account_id: form.value.account_id.trim() }, password.value)
    password.value = ''
    open.value = false
    emit('saved')
  } catch (e) {
    error.value = apiErrorMessage(e, 'agent.broker.saveFailed')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="agent-broker">
    <template v-if="!open">
      <button class="btn-secondary-sm" :disabled="busy" @click="openForm">{{ t('agent.broker.edit') }}</button>
      <p v-if="error" class="error-text">{{ error }}</p>
    </template>
    <form v-else class="agent-limits-grid" @submit.prevent="save">
      <div class="agent-broker-intro">
        <div class="agent-broker-title">
          <h4 class="portfolio-form-title">{{ t('agent.broker.title') }}</h4>
          <TradingModeBadge v-if="mode" :mode="mode" />
        </div>
        <p v-if="mode" :class="mode === 'live' ? 'agent-live-warning' : 'agent-limit-hint'">
          {{ mode === 'live' ? t('agent.broker.liveMode') : t('agent.broker.paperMode') }}
        </p>
        <p class="agent-connection-text">{{ t('agent.broker.intro') }}</p>
        <ol class="agent-broker-steps">
          <li>{{ t('agent.broker.step1') }}</li>
          <li>{{ t('agent.broker.step2') }}</li>
          <li>{{ t('agent.broker.step3') }}</li>
        </ol>
      </div>
      <label class="agent-limit-field">
        <span class="agent-limit-label">{{ t('agent.broker.host') }}</span>
        <input v-model="form.host" class="ticker-input" required maxlength="255" autocomplete="off" />
        <span class="agent-limit-hint">{{ t('agent.broker.hostHint') }}</span>
      </label>
      <label class="agent-limit-field">
        <span class="agent-limit-label">{{ t('agent.broker.port') }}</span>
        <input v-model.number="form.port" class="ticker-input" type="number" required min="1" max="65535" />
        <span class="agent-limit-hint">{{ t('agent.broker.portHint') }}</span>
      </label>
      <label class="agent-limit-field">
        <span class="agent-limit-label">{{ t('agent.broker.clientId') }}</span>
        <input v-model.number="form.client_id" class="ticker-input" type="number" required min="0" />
        <span class="agent-limit-hint">{{ t('agent.broker.clientIdHint') }}</span>
      </label>
      <label class="agent-limit-field">
        <span class="agent-limit-label">{{ t('agent.broker.account') }}</span>
        <input v-model="form.account_id" class="ticker-input" required maxlength="20" :placeholder="mode === 'live' ? 'U1234567' : 'DU1234567'" autocomplete="off" />
        <span class="agent-limit-hint">{{ mode === 'live' ? t('agent.broker.accountHintLive') : t('agent.broker.accountHint') }}</span>
      </label>
      <div class="agent-limits-actions">
        <label class="agent-limit-field agent-limit-password">
          <span class="agent-limit-label">{{ t('agent.password') }}</span>
          <PasswordInput v-model="password" required autocomplete="current-password" />
        </label>
        <button class="btn-primary" type="submit" :disabled="busy || !password">
          {{ busy ? t('agent.broker.saving') : t('agent.broker.save') }}
        </button>
        <button v-if="configured" class="btn-secondary-sm" type="button" @click="cancel">{{ t('shared.cancel') }}</button>
      </div>
      <span class="agent-limit-hint agent-limits-actions-hint">{{ t('agent.broker.passwordHint') }}</span>
      <p v-if="error" class="error-text">{{ error }}</p>
    </form>
  </div>
</template>
