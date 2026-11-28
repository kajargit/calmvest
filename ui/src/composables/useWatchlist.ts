import { ref, computed } from 'vue'
import type { StockQuote } from '../types'
import { getWatchlist, addToWatchlist } from '../api'

export const watchlistQuotes = ref<StockQuote[]>([])
export const watchlistLoading = ref(false)
export const watchlistTickers = computed(() => watchlistQuotes.value.map(q => q.ticker))

export async function loadWatchlist() {
  watchlistLoading.value = true
  try {
    watchlistQuotes.value = await getWatchlist()
  } finally {
    watchlistLoading.value = false
  }
}

export async function addTickerToWatchlist(ticker: string) {
  await addToWatchlist(ticker)
  await loadWatchlist()
}
