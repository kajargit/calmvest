<script setup lang="ts">
import { computed, ref } from 'vue'
import axios from 'axios'
import { login, authError, needsSetup, setupAccount } from '../composables/useAuth'
import { apiErrorMessage } from '../agentLimits'
import { t, applyLanguage, language, type Language } from '../i18n'
import LanguageSwitch from './LanguageSwitch.vue'
import BrandMark from './BrandMark.vue'

const MIN_PASSWORD_LENGTH = 8

const username = ref('')
const password = ref('')
const passwordAgain = ref('')
const showPassword = ref(false)
const accepted = ref(false)
const error = ref('')
const submitting = ref(false)
const chosenLanguage = ref<Language | null>(null)
const errorText = computed(() => error.value || (authError.value ? t(authError.value) : ''))

function chooseLanguage(next: Language) {
  chosenLanguage.value = next
  applyLanguage(next)
}

function setupProblem(): string {
  if (password.value.length < MIN_PASSWORD_LENGTH) return t('serverMessages.password_too_short')
  if (!/[^\p{L}\p{N}\s]/u.test(password.value)) return t('serverMessages.password_needs_special')
  if (password.value !== passwordAgain.value) return t('setup.mismatch')
  return ''
}

async function createFirstAccount() {
  error.value = setupProblem()
  if (error.value) return
  try {
    await setupAccount(username.value.trim(), password.value, chosenLanguage.value ?? language.value)
  } catch (e) {
    error.value = apiErrorMessage(e, 'setup.failed')
    if (axios.isAxiosError(e) && e.response?.status === 409) needsSetup.value = false
  }
}

async function signIn() {
  try {
    await login(username.value, password.value, chosenLanguage.value)
  } catch (e) {
    error.value = axios.isAxiosError(e) && e.response?.status === 401 ? t('auth.invalidCredentials') : t('auth.loginFailed')
  }
}

async function submit() {
  error.value = ''
  submitting.value = true
  try {
    await (needsSetup.value ? createFirstAccount() : signIn())
    if (!error.value) {
      password.value = ''
      passwordAgain.value = ''
    }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="login-view">
    <aside class="login-brand">
      <div class="login-logo">
        <BrandMark />
        <span class="login-logo-name">Calm<b>vest</b></span>
      </div>

      <div class="login-collage" aria-hidden="true">
        <div class="lc-card lc-watchlist">
          <div class="lc-title">{{ t('login.collage.watchlist') }}</div>
          <div class="lc-row">
            <span class="lc-ticker">NVDA<small>Nvidia</small></span>
            <svg class="lc-spark lc-up" viewBox="0 0 60 20"><path d="M0 16 L10 13 L20 14 L30 9 L40 10 L50 5 L60 3" /></svg>
            <span class="lc-change lc-up">+2,4%</span>
          </div>
          <div class="lc-row">
            <span class="lc-ticker">AAPL<small>Apple</small></span>
            <svg class="lc-spark lc-up" viewBox="0 0 60 20"><path d="M0 12 L10 14 L20 11 L30 12 L40 9 L50 10 L60 7" /></svg>
            <span class="lc-change lc-up">+0,8%</span>
          </div>
          <div class="lc-row">
            <span class="lc-ticker">TSM1T<small>Tallinna Sadam</small></span>
            <svg class="lc-spark lc-down" viewBox="0 0 60 20"><path d="M0 6 L10 8 L20 7 L30 11 L40 10 L50 13 L60 14" /></svg>
            <span class="lc-change lc-down">−0,6%</span>
          </div>
        </div>

        <div class="lc-card lc-gauge">
          <div class="lc-title">{{ t('login.collage.sentiment') }}</div>
          <svg viewBox="0 0 100 56">
            <path class="lc-gauge-track" d="M10 50 A40 40 0 0 1 90 50" pathLength="100" />
            <path class="lc-gauge-fill" d="M10 50 A40 40 0 0 1 90 50" pathLength="100" />
          </svg>
          <div class="lc-gauge-score">62<span>{{ t('login.collage.greed') }}</span></div>
        </div>

        <div class="lc-card lc-ai">
          <div class="lc-title"><span class="lc-ai-badge">AI</span> {{ t('login.collage.summary') }} · NVDA</div>
          <p>{{ t('login.collage.summaryText') }}</p>
        </div>

        <div class="lc-card lc-allocation">
          <svg viewBox="0 0 42 42">
            <circle class="lc-donut lc-donut--stocks" cx="21" cy="21" r="15.9" pathLength="100" />
            <circle class="lc-donut lc-donut--gold" cx="21" cy="21" r="15.9" pathLength="100" />
            <circle class="lc-donut lc-donut--silver" cx="21" cy="21" r="15.9" pathLength="100" />
          </svg>
          <ul>
            <li><i class="lc-dot lc-dot--stocks"></i>{{ t('login.collage.stocks') }} <b>68%</b></li>
            <li><i class="lc-dot lc-dot--gold"></i>{{ t('login.collage.gold') }} <b>22%</b></li>
            <li><i class="lc-dot lc-dot--silver"></i>{{ t('login.collage.silver') }} <b>10%</b></li>
          </ul>
        </div>
      </div>

      <div class="login-brand-copy">
        <h1>{{ t('login.brandTitle') }}</h1>
        <p>{{ t('login.brandText') }}</p>
      </div>
    </aside>

    <main class="login-main">
      <LanguageSwitch class="login-language" @choose="chooseLanguage" />
      <form class="login-form" @submit.prevent="submit">
        <div class="login-logo login-logo--compact">
          <BrandMark />
          <span class="login-logo-name">Calm<b>vest</b></span>
        </div>

        <div class="login-heading">
          <h2>{{ needsSetup ? t('setup.title') : t('login.welcome') }}</h2>
          <p>{{ needsSetup ? t('setup.subtitle') : t('login.subtitle') }}</p>
        </div>

        <label class="login-field">
          <span>{{ t('login.username') }}</span>
          <input v-model="username" class="login-input" autocomplete="username" autofocus required />
        </label>

        <label class="login-field">
          <span>{{ t('login.password') }}</span>
          <span class="login-password">
            <input
              v-model="password"
              class="login-input"
              :type="showPassword ? 'text' : 'password'"
              :autocomplete="needsSetup ? 'new-password' : 'current-password'"
              required
            />
            <button
              type="button"
              class="login-password-toggle"
              :aria-label="showPassword ? t('login.hidePassword') : t('login.showPassword')"
              :title="showPassword ? t('login.hidePassword') : t('login.showPassword')"
              @click="showPassword = !showPassword"
            >
              <svg v-if="showPassword" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M3 3l18 18" />
                <path d="M10.6 5.1A10.4 10.4 0 0 1 12 5c6 0 9.5 7 9.5 7a17 17 0 0 1-3.1 4M6.6 6.6A17 17 0 0 0 2.5 12S6 19 12 19a9.8 9.8 0 0 0 5.4-1.6" />
                <path d="M9.9 9.9a3 3 0 0 0 4.2 4.2" />
              </svg>
              <svg v-else viewBox="0 0 24 24" aria-hidden="true">
                <path d="M2.5 12S6 5 12 5s9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
            </button>
          </span>
        </label>

        <template v-if="needsSetup">
          <span class="login-hint">{{ t('setup.passwordHint') }}</span>
          <label class="login-field">
            <span>{{ t('setup.passwordAgain') }}</span>
            <input
              v-model="passwordAgain"
              class="login-input"
              :type="showPassword ? 'text' : 'password'"
              autocomplete="new-password"
              required
            />
          </label>
        </template>

        <template v-if="needsSetup">
          <p class="disclaimer">{{ t('setup.disclaimer') }}</p>
          <label class="login-accept">
            <input v-model="accepted" type="checkbox" required />
            <span>{{ t('setup.accept') }}</span>
          </label>
        </template>

        <p v-if="errorText" class="login-error" role="alert">{{ errorText }}</p>

        <button class="btn-primary login-submit" type="submit" :disabled="submitting || (needsSetup && !accepted)">
          <template v-if="needsSetup">{{ submitting ? t('setup.submitting') : t('setup.submit') }}</template>
          <template v-else>{{ submitting ? t('login.submitting') : t('login.submit') }}</template>
        </button>
      </form>
    </main>
  </div>
</template>
