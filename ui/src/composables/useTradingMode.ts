import { ref } from 'vue'
import { getBrokerMode } from '../api'

const mode = ref<string | null>(null)
let request: Promise<void> | null = null

function load() {
  request = getBrokerMode()
    .then(r => { mode.value = r.mode })
    .catch(() => { request = null })
}

export function useTradingMode() {
  if (!request) load()
  return { mode }
}
