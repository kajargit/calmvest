import { ref } from 'vue'
import axios from 'axios'
import type { CurrentUser } from '../types'
import { createAccount, getMe, getSetupStatus, login as loginRequest, logout as logoutRequest, saveLanguage, setUnauthorizedHandler } from '../api'
import { applyLanguage, type Language } from '../i18n'

export const currentUser = ref<CurrentUser | null>(null)
export const sessionChecked = ref(false)
export const needsSetup = ref(false)
export const accountJustCreated = ref(false)
export const authError = ref<'' | 'auth.serverUnreachable'>('')

setUnauthorizedHandler(() => { currentUser.value = null })

function signedIn(user: CurrentUser) {
  currentUser.value = user
  applyLanguage(user.language)
}

async function loadSetupStatus() {
  try {
    needsSetup.value = (await getSetupStatus()).needs_setup
  } catch {
    authError.value = 'auth.serverUnreachable'
  }
}

export async function checkSession() {
  try {
    signedIn(await getMe())
  } catch (e) {
    currentUser.value = null
    if (axios.isAxiosError(e) && e.response?.status === 401) {
      await loadSetupStatus()
    } else {
      authError.value = 'auth.serverUnreachable'
    }
  } finally {
    sessionChecked.value = true
  }
}

export async function login(username: string, password: string, chosenLanguage: Language | null) {
  let user = await loginRequest(username, password)
  if (chosenLanguage && chosenLanguage !== user.language) {
    user = await saveLanguage(chosenLanguage)
  }
  signedIn(user)
  authError.value = ''
}

export async function setupAccount(username: string, password: string, language: Language) {
  const user = await createAccount(username, password, language)
  accountJustCreated.value = true
  signedIn(user)
  needsSetup.value = false
  authError.value = ''
}

export async function changeLanguage(next: Language) {
  applyLanguage(next)
  if (currentUser.value && currentUser.value.language !== next) {
    currentUser.value = await saveLanguage(next)
  }
}

export async function logout() {
  await logoutRequest()
  currentUser.value = null
}
