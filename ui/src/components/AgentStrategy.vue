<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import { ref, computed, onMounted } from 'vue'
import type { AgentSettings, AgentStrategy, StrategyTarget } from '../types'
import { getAgentStrategy, updateAgentStrategy } from '../api'
import { apiErrorMessage, fmtLimit } from '../agentLimits'
import { MODEL_PORTFOLIOS, tickerName, matchingModel, type ModelPortfolio } from '../agentModels'
import AgentAiSuggestion from './AgentAiSuggestion.vue'

const props = defineProps<{ settings: AgentSettings }>()

interface Row { symbol: string; pct: string }
type Source = 'model' | 'ai' | 'manual'

const SOURCES: Source[] = ['model', 'ai', 'manual']

const saved = ref<AgentStrategy | null>(null)
const rows = ref<Row[]>([])
const amount = ref('')
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const savedAt = ref<Date | null>(null)
const source = ref<Source>('model')

const tradeMax = computed(() => Math.min(props.settings.trade_max_eur, props.settings.caps.trade_eur))

function toNumber(raw: string): number {
  const text = raw.replace(',', '.').trim()
  return text === '' ? NaN : Number(text)
}

function resetForm(strategy: AgentStrategy) {
  saved.value = strategy
  rows.value = strategy.targets.map(t => ({ symbol: t.symbol, pct: String(t.target_pct) }))
  amount.value = String(strategy.amount_per_proposal_eur)
  source.value = !strategy.targets.length || matchingModel(strategy.targets) ? 'model' : 'manual'
}

function onAiApplied(strategy: AgentStrategy) {
  resetForm(strategy)
  source.value = 'manual'
  savedAt.value = new Date()
}

function onAiEdit(targets: StrategyTarget[]) {
  rows.value = targets.map(t => ({ symbol: t.symbol, pct: String(t.target_pct) }))
  source.value = 'manual'
}

function chooseModel(model: ModelPortfolio) {
  rows.value = model.targets.map(t => ({ symbol: t.symbol, pct: String(t.target_pct) }))
}

const draft = computed<AgentStrategy>(() => ({
  amount_per_proposal_eur: toNumber(amount.value),
  targets: rows.value.map(r => ({ symbol: r.symbol.trim().toUpperCase(), target_pct: toNumber(r.pct) })),
}))

const selectedModel = computed(() => matchingModel(draft.value.targets))

const totalPct = computed(() => draft.value.targets.reduce((sum, t) => sum + (Number.isFinite(t.target_pct) ? t.target_pct : 0), 0))
const totalOk = computed(() => !rows.value.length || Math.abs(totalPct.value - 100) <= 0.01)
const complete = computed(() =>
  Number.isFinite(draft.value.amount_per_proposal_eur)
  && draft.value.targets.every(t => t.symbol !== '' && Number.isFinite(t.target_pct)),
)
const changed = computed(() => !!saved.value && JSON.stringify(draft.value) !== JSON.stringify(saved.value))
const canSave = computed(() => changed.value && complete.value && totalOk.value && !saving.value)

async function load() {
  loading.value = true
  error.value = ''
  try {
    resetForm(await getAgentStrategy())
  } catch (e) {
    error.value = apiErrorMessage(e, 'strategy.loadFailed')
  } finally {
    loading.value = false
  }
}

async function save() {
  if (!canSave.value) return
  saving.value = true
  error.value = ''
  try {
    resetForm(await updateAgentStrategy(draft.value))
    savedAt.value = new Date()
  } catch (e) {
    error.value = apiErrorMessage(e, 'strategy.saveFailed')
  } finally {
    saving.value = false
  }
}

function cancel() {
  if (saved.value) resetForm(saved.value)
}

function addRow() {
  rows.value.push({ symbol: '', pct: '' })
}

function removeRow(index: number) {
  rows.value.splice(index, 1)
}

onMounted(load)
</script>

<template>
  <div class="panel agent-limits">
    <div class="agent-limits-head">
      <h3 class="panel-title">{{ t('strategy.title') }}</h3>
      <span class="dash-muted">{{ t('strategy.intro') }}</span>
    </div>

    <div v-if="loading" class="dash-skeleton" role="status" :aria-label="t('shared.loading')">
      <span class="dash-skeleton-line"></span><span class="dash-skeleton-line"></span>
    </div>
    <p v-else-if="!saved" class="error-text">{{ error }}</p>
    <form v-else class="agent-strategy" @submit.prevent="save">
      <label class="agent-limit-field agent-strategy-amount">
        <span class="agent-limit-label">{{ t('strategy.amount') }}</span>
        <span class="agent-limit-input-row">
          <input v-model="amount" class="ticker-input" inputmode="decimal" />
          <span class="agent-limit-unit">€</span>
        </span>
        <span class="agent-limit-hint">{{ t('strategy.amountHint', { max: fmtLimit(tradeMax, '€') }) }}</span>
      </label>

      <div class="agent-strategy-targets">
        <span class="agent-limit-label">{{ t('strategy.targets') }}</span>
        <div class="view-tabs anchor-tabs agent-strategy-sources" role="group" :aria-label="t('strategy.sourceLabel')">
          <button
            v-for="id in SOURCES"
            :key="id"
            type="button"
            :class="['anchor-tab', { active: source === id }]"
            :aria-pressed="source === id"
            @click="source = id"
          >{{ t(`strategy.sources.${id}`) }}</button>
        </div>
      </div>

      <div v-if="source === 'model'" class="agent-strategy-targets">
        <div class="agent-model-grid">
          <button
            v-for="m in MODEL_PORTFOLIOS"
            :key="m.id"
            type="button"
            :class="['agent-model-card', { 'agent-model-card--active': selectedModel?.id === m.id }]"
            :aria-pressed="selectedModel?.id === m.id"
            @click="chooseModel(m)"
          >
            <strong>{{ m.label }}</strong>
            <span class="agent-limit-hint">{{ m.description }}</span>
            <span class="agent-model-targets">{{ m.targets.map(target => `${target.symbol} ${target.target_pct} %`).join(' · ') }}</span>
          </button>
        </div>
        <ul v-if="selectedModel" class="agent-model-legend">
          <li v-for="target in selectedModel.targets" :key="target.symbol"><strong>{{ target.symbol }}</strong> – {{ tickerName(target.symbol) }}</li>
        </ul>
        <p v-else-if="rows.length" class="agent-limit-hint">{{ t('strategy.noModelMatch') }}</p>
        <p class="agent-limit-hint">{{ t('strategy.modelNote') }}</p>
      </div>

      <AgentAiSuggestion v-else-if="source === 'ai'" @applied="onAiApplied" @edit="onAiEdit" />

      <div v-else class="agent-strategy-targets">
        <p v-if="!rows.length" class="empty-insider">{{ t('strategy.noTargets') }}</p>
        <div v-for="(row, index) in rows" :key="index" class="agent-strategy-row">
          <input v-model="row.symbol" class="ticker-input agent-strategy-symbol" placeholder="VOO" aria-label="Ticker" />
          <span class="agent-limit-input-row">
            <input v-model="row.pct" class="ticker-input agent-strategy-pct" inputmode="decimal" :aria-label="t('strategy.targetPct')" />
            <span class="agent-limit-unit">%</span>
          </span>
          <button class="btn-secondary-sm" type="button" :aria-label="t('strategy.removeRow', { name: row.symbol || t('strategy.row') })" @click="removeRow(index)">{{ t('strategy.remove') }}</button>
        </div>
        <div class="agent-strategy-footer">
          <button class="btn-secondary-sm" type="button" @click="addRow">{{ t('strategy.addTicker') }}</button>
          <span v-if="rows.length" :class="totalOk ? 'agent-limit-hint' : 'agent-limit-error'">
            {{ t('strategy.total', { pct: fmtLimit(Math.round(totalPct * 100) / 100, '%') }) }}<template v-if="!totalOk">{{ t('strategy.mustBe100') }}</template>
          </span>
        </div>
      </div>

      <div class="agent-limits-actions">
        <button class="btn-primary" type="submit" :disabled="!canSave">{{ saving ? t('shared.saving') : t('shared.save') }}</button>
        <button v-if="changed" class="btn-secondary-sm" type="button" @click="cancel">{{ t('shared.cancel') }}</button>
        <span v-if="savedAt && !changed" class="dash-muted">{{ t('strategy.savedAt', { time: savedAt.toLocaleTimeString(intlLocale, { hour: '2-digit', minute: '2-digit' }) }) }}</span>
      </div>
      <p v-if="error" class="error-text">{{ error }}</p>
    </form>
  </div>
</template>
