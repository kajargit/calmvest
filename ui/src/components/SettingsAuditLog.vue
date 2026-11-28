<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { AgentAuditEntry } from '../types'
import { getSettingsAudit } from '../api'
import { apiErrorMessage } from '../agentLimits'
import { providerName } from '../serverMessages'
import { i18n, intlLocale, t, type MessageKey } from '../i18n'

const entries = ref<AgentAuditEntry[]>([])
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    entries.value = await getSettingsAudit()
  } catch (e) {
    error.value = apiErrorMessage(e, 'settings.log.loadFailed')
  } finally {
    loading.value = false
  }
}

function eventLabel(event: string) {
  const key = `settings.log.events.${event}`
  return i18n.global.te(key) ? t(key as MessageKey) : event
}

function changeLines(entry: AgentAuditEntry): string[] {
  const details = entry.details
  if (entry.event === 'api_key_changed') {
    const provider = providerName(details.provider)
    return [details.old_last4
      ? t('settings.log.apiKeyChanged', { provider, from: String(details.old_last4), to: String(details.new_last4) })
      : t('settings.log.apiKeyAdded', { provider, to: String(details.new_last4) })]
  }
  if (entry.event === 'auto_proposals_changed') return [details.new ? t('settings.log.on') : t('settings.log.off')]
  if (entry.event === 'broker_connection_changed') {
    const values = details.new as { host: string; port: number; client_id: number; account_id: string } | undefined
    return values ? [t('audit.brokerConnection', { address: `${values.host}:${values.port}`, clientId: values.client_id, account: values.account_id })] : []
  }
  return []
}

function fmtWhen(iso: string) {
  return new Date(`${iso}Z`).toLocaleString(intlLocale.value, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
defineExpose({ load })
</script>

<template>
  <div class="panel">
    <div class="agent-limits-head">
      <h3 class="panel-title">{{ t('settings.log.title') }}</h3>
      <span class="dash-muted">{{ t('settings.log.intro') }}</span>
    </div>
    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <p v-else-if="error" class="error-text">{{ error }}</p>
    <p v-else-if="!entries.length" class="empty-insider">{{ t('settings.log.empty') }}</p>
    <table v-else class="insider-table portfolio-table">
      <thead>
        <tr>
          <th>{{ t('audit.time') }}</th>
          <th>{{ t('audit.event') }}</th>
          <th>{{ t('audit.change') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="entry in entries" :key="entry.id">
          <td class="agent-audit-when">{{ fmtWhen(entry.created_at) }}</td>
          <td>{{ eventLabel(entry.event) }}</td>
          <td>
            <span v-for="line in changeLines(entry)" :key="line" class="agent-audit-line">{{ line }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
