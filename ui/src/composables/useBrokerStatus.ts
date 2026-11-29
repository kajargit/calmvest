import { ref } from 'vue'
import axios from 'axios'
import type { BrokerAccount } from '../types'
import { getBrokerAccount } from '../api'

export type ConnectionState =
  | 'loading' | 'connected' | 'not-configured' | 'unreachable' | 'wrong-account' | 'mode-mismatch' | 'error'

const ERROR_STATES: Record<number, ConnectionState> = {
  404: 'not-configured',
  503: 'unreachable',
  409: 'wrong-account',
}

function errorState(e: unknown): ConnectionState {
  if (!axios.isAxiosError(e) || !e.response) return 'error'
  if (e.response.data?.detail?.code === 'account_mode_mismatch') return 'mode-mismatch'
  return ERROR_STATES[e.response.status] ?? 'error'
}

export function useBrokerStatus() {
  const state = ref<ConnectionState>('loading')
  const account = ref<BrokerAccount | null>(null)
  const checkedAt = ref<Date | null>(null)

  async function load() {
    state.value = 'loading'
    try {
      account.value = await getBrokerAccount()
      state.value = 'connected'
    } catch (e) {
      account.value = null
      state.value = errorState(e)
    } finally {
      checkedAt.value = new Date()
    }
  }

  return { state, account, checkedAt, load }
}
