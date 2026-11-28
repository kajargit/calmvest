import { ref } from 'vue'
import axios from 'axios'
import type { ApiKeyProvider } from '../types'

const MISSING_KEY_STATUS = 409
const MISSING_KEY_CODE = 'api_key_missing'

export const missingApiKey = ref<ApiKeyProvider | null>(null)

export function reportMissingApiKey(error: unknown) {
  if (!axios.isAxiosError(error) || error.response?.status !== MISSING_KEY_STATUS) return
  const detail = error.response.data?.detail
  if (detail?.code === MISSING_KEY_CODE) missingApiKey.value = detail.params?.provider ?? null
}

export function clearMissingApiKey(provider?: ApiKeyProvider) {
  if (!provider || missingApiKey.value === provider) missingApiKey.value = null
}
