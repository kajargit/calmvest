<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import { ref, computed, watch } from 'vue'
import type { AgentLimitValues, AgentSettings } from '../types'
import { updateAgentSettings } from '../api'
import { LIMIT_FIELDS, apiErrorMessage, fmtLimit, pickLimits, type LimitField } from '../agentLimits'
import PasswordInput from './PasswordInput.vue'

const props = defineProps<{ settings: AgentSettings }>()
const emit = defineEmits<{ saved: [settings: AgentSettings] }>()

const form = ref<Record<string, string>>({})
const password = ref('')
const saving = ref(false)
const error = ref('')
const savedAt = ref<Date | null>(null)

function resetForm(settings: AgentSettings) {
  form.value = Object.fromEntries(LIMIT_FIELDS.map(f => [f.key, String(settings[f.key])]))
  password.value = ''
}

watch(() => props.settings, resetForm, { immediate: true })

function parsed(field: LimitField): number | null {
  const raw = (form.value[field.key] ?? '').replace(',', '.').trim()
  if (raw === '') return null
  const value = Number(raw)
  if (!Number.isFinite(value) || value < 0) return null
  if (field.integer && !Number.isInteger(value)) return null
  return value
}

function fieldError(field: LimitField): string {
  const value = parsed(field)
  if (value === null) return field.integer ? t('limits.integerRequired') : t('limits.numberRequired')
  if (field.max !== undefined && value > field.max) return t('limits.upTo', { max: field.max, unit: field.unit === 'tk' ? t('limits.pcs') : field.unit })
  const cap = field.cap ? props.settings.caps[field.cap] : undefined
  if (cap !== undefined && value > cap) return t('limits.serverCap', { cap: fmtLimit(cap, '€') })
  return ''
}

const hasErrors = computed(() => LIMIT_FIELDS.some(f => fieldError(f) !== ''))
const values = computed<AgentLimitValues | null>(() => {
  if (hasErrors.value) return null
  return Object.fromEntries(LIMIT_FIELDS.map(f => [f.key, parsed(f)])) as unknown as AgentLimitValues
})
const current = computed(() => pickLimits(props.settings))
const changed = computed(() => !!values.value && LIMIT_FIELDS.some(f => values.value![f.key] !== current.value[f.key]))
const raises = computed(() => !!values.value && LIMIT_FIELDS.some(f => values.value![f.key] > current.value[f.key]))
const canSave = computed(() => changed.value && !hasErrors.value && (!raises.value || password.value !== '') && !saving.value)

async function save() {
  if (!values.value || !canSave.value) return
  saving.value = true
  error.value = ''
  try {
    const updated = await updateAgentSettings(values.value, raises.value ? password.value : undefined)
    savedAt.value = new Date()
    emit('saved', updated)
  } catch (e) {
    error.value = apiErrorMessage(e, 'limits.saveFailed')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="panel agent-limits">
    <div class="agent-limits-head">
      <h3 class="panel-title">{{ t('limits.title') }}</h3>
      <span class="dash-muted">{{ t('limits.intro') }}</span>
    </div>

    <form class="agent-limits-grid" @submit.prevent="save">
      <label v-for="field in LIMIT_FIELDS" :key="field.key" class="agent-limit-field">
        <span class="agent-limit-label">{{ field.label }}</span>
        <span class="agent-limit-input-row">
          <input
            v-model="form[field.key]"
            class="ticker-input"
            inputmode="decimal"
            :aria-invalid="fieldError(field) !== ''"
            :aria-describedby="`hint-${field.key}`"
          />
          <span class="agent-limit-unit">{{ field.unit === 'tk' ? t('limits.pcs') : field.unit }}</span>
        </span>
        <span :id="`hint-${field.key}`" :class="fieldError(field) ? 'agent-limit-error' : 'agent-limit-hint'">
          {{ fieldError(field) || field.hint }}<template v-if="!fieldError(field) && field.cap">{{ t('limits.cap', { cap: fmtLimit(settings.caps[field.cap], '€') }) }}</template>
        </span>
      </label>

      <div class="agent-limits-actions">
        <label v-if="raises" class="agent-limit-field agent-limit-password">
          <span class="agent-limit-label">{{ t('limits.password') }}</span>
          <PasswordInput v-model="password" autocomplete="current-password" />
        </label>
        <button class="btn-primary" type="submit" :disabled="!canSave">{{ saving ? t('shared.saving') : t('shared.save') }}</button>
        <button v-if="changed" class="btn-secondary-sm" type="button" @click="resetForm(settings)">{{ t('shared.cancel') }}</button>
        <span v-if="savedAt && !changed" class="dash-muted">{{ t('limits.savedAt', { time: savedAt.toLocaleTimeString(intlLocale, { hour: '2-digit', minute: '2-digit' }) }) }}</span>
      </div>
      <span v-if="raises" class="agent-limit-hint agent-limits-actions-hint">{{ t('limits.passwordHint') }}</span>
      <p v-if="error" class="error-text">{{ error }}</p>
    </form>
  </div>
</template>
