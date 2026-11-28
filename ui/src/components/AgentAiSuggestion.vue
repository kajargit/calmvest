<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import { ref, computed, onMounted } from 'vue'
import type { AgentStrategy, AgentSuggestion, AllocationRequest, StrategyTarget, SuggestionResearch } from '../types'
import { applyAgentSuggestion, createAgentSuggestion, discardAgentSuggestion, getLatestAgentSuggestion } from '../api'
import { apiErrorMessage } from '../agentLimits'
import { fmtPrice } from '../agentOrders'
import { messageText } from '../serverMessages'

const emit = defineEmits<{ applied: [strategy: AgentStrategy]; edit: [targets: StrategyTarget[]] }>()

const RISK_LEVELS = [
  { value: 1, get label() { return t('aiSuggestion.risk.1') } },
  { value: 2, get label() { return t('aiSuggestion.risk.2') } },
  { value: 3, get label() { return t('aiSuggestion.risk.3') } },
  { value: 4, get label() { return t('aiSuggestion.risk.4') } },
  { value: 5, get label() { return t('aiSuggestion.risk.5') } },
]

const form = ref<AllocationRequest>({ horizon_years: 10, risk_level: 3, bonds_allowed: true, preferences: '', deep_research: false })
const suggestion = ref<AgentSuggestion | null>(null)
const loading = ref(true)
const asking = ref(false)
const deciding = ref(false)
const error = ref('')

const pending = computed(() => (suggestion.value?.status === 'pending' ? suggestion.value : null))
const researchBySymbol = computed(() => Object.fromEntries((pending.value?.research ?? []).map(r => [r.symbol, r])))

async function load() {
  loading.value = true
  try {
    suggestion.value = await getLatestAgentSuggestion()
    if (suggestion.value) form.value = { ...suggestion.value.answers }
  } catch (e) {
    error.value = apiErrorMessage(e, 'aiSuggestion.loadFailed')
  } finally {
    loading.value = false
  }
}

async function ask() {
  asking.value = true
  error.value = ''
  try {
    suggestion.value = await createAgentSuggestion({ ...form.value, preferences: form.value.preferences.trim() })
  } catch (e) {
    error.value = apiErrorMessage(e, 'aiSuggestion.askFailed')
  } finally {
    asking.value = false
  }
}

async function apply() {
  if (!pending.value) return
  deciding.value = true
  error.value = ''
  try {
    const strategy = await applyAgentSuggestion(pending.value.id)
    suggestion.value = { ...pending.value, status: 'applied' }
    emit('applied', strategy)
  } catch (e) {
    error.value = apiErrorMessage(e, 'aiSuggestion.applyFailed')
  } finally {
    deciding.value = false
  }
}

async function discard() {
  if (!pending.value) return
  deciding.value = true
  error.value = ''
  try {
    suggestion.value = await discardAgentSuggestion(pending.value.id)
  } catch (e) {
    error.value = apiErrorMessage(e, 'aiSuggestion.discardFailed')
  } finally {
    deciding.value = false
  }
}

function edit() {
  if (!pending.value) return
  emit('edit', pending.value.targets.map(target => ({ symbol: target.symbol, target_pct: target.target_pct })))
}

function priceText(r: SuggestionResearch | undefined) {
  return r?.price === null || r?.price === undefined ? t('aiSuggestion.missing') : fmtPrice(r.price, r.currency)
}

function fmtNumber(value: number | null | undefined, digits = 2) {
  return value === null || value === undefined ? t('aiSuggestion.missing') : value.toLocaleString(intlLocale.value, { maximumFractionDigits: digits })
}

function analysts(r: SuggestionResearch | undefined) {
  const a = r?.analysts
  if (!a) return t('aiSuggestion.missing')
  const buy = (a.strongBuy ?? 0) + (a.buy ?? 0)
  const sell = (a.sell ?? 0) + (a.strongSell ?? 0)
  return t('aiSuggestion.analysts', { buy, hold: a.hold ?? 0, sell })
}

onMounted(load)
</script>

<template>
  <div class="agent-strategy-targets">
    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <template v-else>
      <div class="agent-ai-form">
        <label class="agent-limit-field">
          <span class="agent-limit-label">{{ t('aiSuggestion.horizon') }}</span>
          <span class="agent-limit-input-row">
            <input v-model.number="form.horizon_years" class="ticker-input agent-strategy-pct" type="number" min="1" max="50" />
            <span class="agent-limit-unit">{{ t('aiSuggestion.years') }}</span>
          </span>
        </label>
        <label class="agent-limit-field">
          <span class="agent-limit-label">{{ t('aiSuggestion.riskLevel') }}</span>
          <select v-model.number="form.risk_level" class="ticker-input">
            <option v-for="r in RISK_LEVELS" :key="r.value" :value="r.value">{{ r.label }}</option>
          </select>
        </label>
        <label class="agent-ai-check">
          <input v-model="form.bonds_allowed" type="checkbox" /> {{ t('aiSuggestion.bondsAllowed') }}
        </label>
        <label class="agent-limit-field agent-ai-preferences">
          <span class="agent-limit-label">{{ t('aiSuggestion.preferences') }}</span>
          <textarea v-model="form.preferences" class="ticker-input" rows="2" maxlength="500" :placeholder="t('aiSuggestion.preferencesPlaceholder')"></textarea>
        </label>
        <label class="agent-ai-check">
          <input v-model="form.deep_research" type="checkbox" /> {{ t('aiSuggestion.deepResearch') }}
        </label>
        <div class="agent-limits-actions">
          <button class="btn-primary" type="button" :disabled="asking || deciding" @click="ask">
            {{ asking ? t('aiSuggestion.asking') : t('aiSuggestion.ask') }}
          </button>
          <span v-if="asking" class="dash-muted">{{ t('aiSuggestion.mayTakeMinutes') }}</span>
        </div>
      </div>
      <p v-if="error" class="error-text">{{ error }}</p>

      <div v-if="pending" class="agent-proposal-card">
        <div class="agent-proposal-title">
          <strong>{{ t('aiSuggestion.title') }}</strong>
          <span class="dash-muted">{{ new Date(`${pending.created_at}Z`).toLocaleString(intlLocale, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) }} · {{ pending.model }}</span>
        </div>
        <p class="agent-connection-text">{{ pending.summary }}</p>

        <table class="insider-table portfolio-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>{{ t('aiSuggestion.target') }}</th>
              <th>{{ t('aiSuggestion.reason') }}</th>
              <th>{{ t('aiSuggestion.data') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="target in pending.targets" :key="target.symbol">
              <td><strong>{{ target.symbol }}</strong><span class="agent-proposal-trigger">{{ researchBySymbol[target.symbol]?.name ?? '' }}</span></td>
              <td>{{ fmtNumber(target.target_pct) }} %</td>
              <td class="agent-proposal-note">{{ target.reason }}</td>
              <td class="agent-proposal-note">
                <span class="agent-audit-line">{{ t('aiSuggestion.price', { value: priceText(researchBySymbol[target.symbol]) }) }}</span>
                <template v-if="researchBySymbol[target.symbol]?.currency === 'USD'">
                  <span class="agent-audit-line">{{ t('aiSuggestion.analystsLabel', { value: analysts(researchBySymbol[target.symbol]) }) }}</span>
                  <span class="agent-audit-line">{{ t('aiSuggestion.priceTarget', { value: fmtNumber(researchBySymbol[target.symbol]?.price_target?.mean) }) }}</span>
                </template>
                <span v-for="n in (researchBySymbol[target.symbol]?.news ?? []).slice(0, 2)" :key="n" class="agent-audit-line dash-muted">„{{ n }}“</span>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="pending.risks.length">
          <span class="agent-limit-label">{{ t('aiSuggestion.risks') }}</span>
          <ul class="agent-model-legend">
            <li v-for="r in pending.risks" :key="r">{{ r }}</li>
          </ul>
        </div>
        <details v-if="pending.web_notes">
          <summary class="agent-limit-label">{{ t('aiSuggestion.webResearch') }}</summary>
          <p class="agent-connection-text agent-ai-notes">{{ pending.web_notes }}</p>
        </details>
        <p v-if="pending.dropped.length" class="agent-proposal-skipped">
          {{ t('aiSuggestion.dropped') }}
          <span v-for="d in pending.dropped" :key="d.symbol">{{ d.symbol }} – {{ messageText(d.reason) }}</span>
        </p>
        <p class="agent-limit-hint">{{ t('aiSuggestion.disclaimer') }}</p>
        <div class="agent-proposal-actions">
          <button class="btn-primary" type="button" :disabled="deciding" @click="apply">{{ t('aiSuggestion.apply') }}</button>
          <button class="btn-secondary-sm" type="button" :disabled="deciding" @click="edit">{{ t('aiSuggestion.editFirst') }}</button>
          <button class="btn-secondary-sm" type="button" :disabled="deciding" @click="discard">{{ t('aiSuggestion.discard') }}</button>
        </div>
      </div>
      <p v-else-if="suggestion?.status === 'applied'" class="agent-proposal-sent">{{ t('aiSuggestion.applied') }}</p>
    </template>
  </div>
</template>
