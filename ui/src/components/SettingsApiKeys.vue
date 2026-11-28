<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { intlLocale, t } from '../i18n'
import type { ApiKeyProvider, ApiKeyStatus } from '../types'
import { checkApiKey, getApiKeys, updateApiKey } from '../api'
import { apiErrorMessage } from '../agentLimits'
import PasswordInput from './PasswordInput.vue'
import { clearMissingApiKey } from '../composables/useMissingApiKey'

const emit = defineEmits<{ changed: [] }>()

type CheckResult = { ok: boolean; text: string }

const keys = ref<ApiKeyStatus[]>([])
const loadError = ref('')
const editing = ref<ApiKeyProvider | null>(null)
const apiKey = ref('')
const password = ref('')
const saving = ref(false)
const saveError = ref('')
const checking = ref<ApiKeyProvider | null>(null)
const checks = ref<Partial<Record<ApiKeyProvider, CheckResult>>>({})

async function load() {
  loadError.value = ''
  try {
    keys.value = await getApiKeys()
  } catch (e) {
    loadError.value = apiErrorMessage(e, 'settings.apiKeys.loadFailed')
  }
}

function startEdit(provider: ApiKeyProvider) {
  editing.value = provider
  apiKey.value = ''
  password.value = ''
  saveError.value = ''
}

function cancelEdit() {
  editing.value = null
  apiKey.value = ''
  password.value = ''
  saveError.value = ''
}

async function save(provider: ApiKeyProvider) {
  saving.value = true
  saveError.value = ''
  try {
    const saved = await updateApiKey(provider, apiKey.value.trim(), password.value)
    keys.value = keys.value.map(k => (k.provider === provider ? saved : k))
    cancelEdit()
    clearMissingApiKey(provider)
    emit('changed')
    await check(provider)
  } catch (e) {
    saveError.value = apiErrorMessage(e, 'settings.apiKeys.saveFailed')
  } finally {
    saving.value = false
  }
}

async function check(provider: ApiKeyProvider) {
  checking.value = provider
  try {
    await checkApiKey(provider)
    checks.value = { ...checks.value, [provider]: { ok: true, text: t('settings.apiKeys.checkOk') } }
  } catch (e) {
    checks.value = { ...checks.value, [provider]: { ok: false, text: apiErrorMessage(e, 'settings.apiKeys.checkFailed') } }
  } finally {
    checking.value = null
  }
}

function fmtWhen(iso: string) {
  return new Date(`${iso}Z`).toLocaleString(intlLocale.value, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
</script>

<template>
  <div class="panel">
    <div class="agent-limits-head">
      <h3 class="panel-title">{{ t('settings.apiKeys.title') }}</h3>
      <span class="dash-muted">{{ t('settings.apiKeys.intro') }}</span>
    </div>
    <p v-if="loadError" class="error-text">{{ loadError }}</p>
    <div v-for="key in keys" :key="key.provider" class="settings-key">
      <div class="settings-key-head">
        <div class="settings-key-name">
          <strong>{{ t(`settings.apiKeys.${key.provider}`) }}</strong>
          <span class="agent-limit-hint">{{ t(`settings.apiKeys.${key.provider}Hint`) }}</span>
        </div>
        <span :class="['status-pill', key.configured ? 'status-pill--ok' : 'status-pill--warn']">
          <span class="status-pill-dot"></span>
          {{ key.configured ? t('settings.apiKeys.configured', { last4: key.last4 ?? '' }) : t('settings.apiKeys.missing') }}
        </span>
        <span v-if="key.updated_at" class="agent-checked-at">{{ t('settings.apiKeys.changedAt', { time: fmtWhen(key.updated_at) }) }}</span>
        <div v-if="editing !== key.provider" class="settings-key-actions">
          <button class="btn-secondary-sm" @click="startEdit(key.provider)">
            {{ key.configured ? t('settings.apiKeys.edit') : t('settings.apiKeys.add') }}
          </button>
          <button v-if="key.configured" class="btn-secondary-sm" :disabled="checking === key.provider" @click="check(key.provider)">
            {{ checking === key.provider ? t('settings.apiKeys.checking') : t('settings.apiKeys.check') }}
          </button>
        </div>
      </div>
      <p v-if="checks[key.provider]" :class="checks[key.provider]?.ok ? 'settings-check-ok' : 'error-text'">
        {{ checks[key.provider]?.text }}
      </p>
      <form v-if="editing === key.provider" class="agent-limits-grid" @submit.prevent="save(key.provider)">
        <label class="agent-limit-field">
          <span class="agent-limit-label">{{ t('settings.apiKeys.key') }}</span>
          <PasswordInput
            v-model="apiKey"
            :show-label="t('settings.apiKeys.showKey')"
            :hide-label="t('settings.apiKeys.hideKey')"
            required maxlength="500" autocomplete="off" spellcheck="false"
          />
        </label>
        <div class="agent-limits-actions">
          <label class="agent-limit-field agent-limit-password">
            <span class="agent-limit-label">{{ t('agent.password') }}</span>
            <PasswordInput v-model="password" required autocomplete="current-password" />
          </label>
          <button class="btn-primary" type="submit" :disabled="saving || !apiKey.trim() || !password">
            {{ saving ? t('settings.apiKeys.saving') : t('settings.apiKeys.save') }}
          </button>
          <button class="btn-secondary-sm" type="button" @click="cancelEdit">{{ t('shared.cancel') }}</button>
        </div>
        <span class="agent-limit-hint agent-limits-actions-hint">{{ t('settings.apiKeys.passwordHint') }}</span>
        <p v-if="saveError" class="error-text">{{ saveError }}</p>
      </form>
    </div>
  </div>
</template>
