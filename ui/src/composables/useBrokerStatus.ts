import { ref } from 'vue'
import axios from 'axios'
import type { BrokerAccount } from '../types'
import { getBrokerAccount, getBrokerMode } from '../api'

export type ConnectionState = 'loading' | 'connected' | 'not-configured' | 'unreachable' | 'wrong-account' | 'error'

const ERROR_STATES: Record<number, ConnectionState> = {
  404: 'not-configured',
  503: 'unreachable',
  409: 'wrong-account',
}

export function useBrokerStatus() {
  const state = ref<ConnectionState>('loading')
  const account = ref<BrokerAccount | null>(null)
  const checkedAt = ref<Date | null>(null)
  const mode = ref<string | null>(null)

  async function load() {
    state.value = 'loading'
    try {
      account.value = await getBrokerAccount()
      state.value = 'connected'
    } catch (e) {
      account.value = null
      const status = axios.isAxiosError(e) ? e.response?.status : undefined
      state.value = (status && ERROR_STATES[status]) || 'error'
    } finally {
      checkedAt.value = new Date()
    }
  }

  async function loadMode() {
    try {
      mode.value = (await getBrokerMode()).mode
    } catch {
      mode.value = null
    }
  }

  return { state, account, checkedAt, mode, load, loadMode }
}
