<script setup lang="ts">
import { intlLocale, t } from '../i18n'
import type { BrokerAccount } from '../types'
import type { ConnectionState } from '../composables/useBrokerStatus'

defineProps<{ title: string; state: ConnectionState; account: BrokerAccount | null; checkedAt: Date | null }>()

const STATUS_TONES: Record<ConnectionState, string> = {
  'loading': 'pending',
  'connected': 'ok',
  'not-configured': 'warn',
  'unreachable': 'error',
  'wrong-account': 'error',
  'mode-mismatch': 'error',
  'error': 'error',
}

function fmtTime(d: Date) {
  return d.toLocaleTimeString(intlLocale.value, { hour: '2-digit', minute: '2-digit' })
}
</script>

<template>
  <div class="agent-connection-head">
    <span class="panel-title">{{ title }}</span>
    <span :class="['status-pill', `status-pill--${STATUS_TONES[state]}`]">
      <span class="status-pill-dot"></span>{{ t(`agent.status.${state}`) }}
    </span>
    <span v-if="checkedAt && state !== 'loading'" class="agent-checked-at">{{ t('agent.checkedAt', { time: fmtTime(checkedAt) }) }}</span>
  </div>

  <p v-if="state === 'loading'" class="loading">{{ t('agent.connectingGateway') }}</p>
  <p v-else-if="state === 'connected' && account" class="agent-connection-text">
    {{ t('agent.brokerAccount') }} <strong>{{ account.account }}</strong>
  </p>
  <p v-else-if="state === 'not-configured'" class="agent-connection-text">{{ t('agent.notConfigured') }}</p>
  <p v-else-if="state === 'unreachable'" class="error-text">{{ t('agent.unreachable') }}</p>
  <p v-else-if="state === 'wrong-account'" class="error-text">{{ t('agent.wrongAccount') }}</p>
  <p v-else-if="state === 'mode-mismatch'" class="error-text">{{ t('agent.modeMismatch') }}</p>
  <p v-else class="error-text">{{ t('agent.accountFailed') }}</p>
</template>
