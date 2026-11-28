<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { AgentAuditEntry } from '../types'
import { getAgentAudit } from '../api'
import { LIMIT_FIELDS, apiErrorMessage, fmtLimit } from '../agentLimits'
import { messageText, type ServerMessage } from '../serverMessages'
import { i18n, type MessageKey, t, intlLocale } from '../i18n'

function eventLabel(event: string) {
  const key = `audit.events.${event}`
  return i18n.global.te(key) ? t(key as MessageKey) : event
}

const entries = ref<AgentAuditEntry[]>([])
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    entries.value = await getAgentAudit()
  } catch (e) {
    error.value = apiErrorMessage(e, 'audit.loadFailed')
  } finally {
    loading.value = false
  }
}

function fmtTargets(targets: Record<string, number>): string {
  const parts = Object.entries(targets).map(([symbol, pct]) => `${symbol} ${fmtLimit(pct, '%')}`)
  return parts.length ? parts.join(', ') : '–'
}

function pairOf<T>(value: unknown): [T, T] | null {
  return Array.isArray(value) && value.length === 2 ? (value as [T, T]) : null
}

function strategyLines(entry: AgentAuditEntry): string[] {
  const lines: string[] = []
  const amount = pairOf<number>(entry.details.amount_per_proposal_eur)
  if (amount) lines.push(t('audit.amount', { from: fmtLimit(amount[0], '€'), to: fmtLimit(amount[1], '€') }))
  const targets = pairOf<Record<string, number>>(entry.details.targets)
  if (targets) lines.push(t('audit.targets', { from: fmtTargets(targets[0]), to: fmtTargets(targets[1]) }))
  if (entry.details.source === 'ai') lines.push(t('audit.sourceAi'))
  return lines
}

function proposalLines(entry: AgentAuditEntry): string[] {
  const { symbol, quantity, status } = entry.details as { symbol?: string | null; quantity?: number | null; status?: string }
  const parts = [symbol && quantity ? `${quantity} ${symbol}` : symbol, status === 'blocked' ? t('audit.blocked') : null]
  return [parts.filter(Boolean).join(' · ')].filter(Boolean)
}

function confirmBlockedLines(entry: AgentAuditEntry): string[] {
  const violations = entry.details.violations
  return Array.isArray(violations) ? violations.map(v => messageText(v as ServerMessage | string)) : []
}

function brokerConnectionLines(entry: AgentAuditEntry): string[] {
  const values = entry.details.new as { host: string; port: number; client_id: number; account_id: string } | undefined
  if (!values) return []
  return [t('audit.brokerConnection', { address: `${values.host}:${values.port}`, clientId: values.client_id, account: values.account_id })]
}

function changeLines(entry: AgentAuditEntry): string[] {
  if (entry.event === 'broker_connection_changed') return brokerConnectionLines(entry)
  if (entry.event === 'strategy_changed') return strategyLines(entry)
  if (entry.event === 'strategy_suggested') return [fmtTargets((entry.details.targets ?? {}) as Record<string, number>)]
  if (entry.event === 'order_submitted') return proposalLines(entry)
  if (entry.event === 'confirm_blocked') return [...proposalLines(entry), ...confirmBlockedLines(entry)]
  if (entry.event === 'proposal_created' || entry.event === 'proposal_rejected') return proposalLines(entry)
  if (entry.event !== 'settings_changed') return []
  return LIMIT_FIELDS.flatMap(field => {
    const change = entry.details[field.key]
    if (!Array.isArray(change) || change.length !== 2) return []
    const [from, to] = change as [number, number]
    return [`${field.label}: ${fmtLimit(from, field.unit)} → ${fmtLimit(to, field.unit)}`]
  })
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
      <h3 class="panel-title">{{ t('audit.title') }}</h3>
      <span class="dash-muted">{{ t('audit.intro') }}</span>
    </div>
    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <p v-else-if="error" class="error-text">{{ error }}</p>
    <p v-else-if="!entries.length" class="empty-insider">{{ t('audit.empty') }}</p>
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
