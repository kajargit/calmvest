<script setup lang="ts">
import { t } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref, onMounted } from 'vue'
import type { StockQuote } from '../types'
import { getWatchlist, addToWatchlist, removeFromWatchlist, getProfile } from '../api'


const emit = defineEmits<{ select: [ticker: string] }>()

const quotes = ref<StockQuote[]>([])
const names = ref<Record<string, string>>({})
const loading = ref(false)
const newTicker = ref('')
const addError = ref('')
const saving = ref(false)

onMounted(load)

async function load() {
  loading.value = true
  try {
    const data = await getWatchlist()
    quotes.value = [...data].sort((a, b) => a.ticker.localeCompare(b.ticker))
    loadNames(quotes.value.map(q => q.ticker))
  } finally {
    loading.value = false
  }
}

function loadNames(tickers: string[]) {
  tickers.forEach(async (ticker) => {
    if (names.value[ticker]) return
    try {
      const p = await getProfile(ticker)
      if (p.name) names.value = { ...names.value, [ticker]: p.name }
    } catch {}
  })
}

async function add() {
  const ticker = newTicker.value.trim()
  if (!ticker) return
  addError.value = ''
  saving.value = true
  try {
    await addToWatchlist(ticker)
    newTicker.value = ''
    await load()
  } catch {
    addError.value = t('watchlist.addFailed')
  } finally {
    saving.value = false
  }
}

async function remove(ticker: string) {
  await removeFromWatchlist(ticker)
  await load()
}

function sym(currency: string) {
  return currency === 'EUR' ? '€' : currency === 'GBP' ? '£' : '$'
}
</script>

<template>
  <div class="watchlist-view">
    <PageHeader :title="t('watchlist.title')" icon="trending" :description="t('watchlist.description')" />

    <div class="panel">
      <div class="portfolio-form" style="margin-bottom: 20px;">
        <div class="portfolio-form-row">
          <input
            v-model="newTicker"
            :placeholder="t('watchlist.addPlaceholder')"
            class="ticker-input"
            @keyup.enter="add"
          />
          <button class="btn-add" :disabled="saving" @click="add">
            {{ saving ? '...' : '+' }}
          </button>
        </div>
        <p v-if="addError" class="error-text">{{ addError }}</p>
      </div>

      <div v-if="loading" class="loading">{{ t('shared.loading') }}</div>
      <p v-else-if="!quotes.length" class="empty-insider">{{ t('watchlist.empty') }}</p>

      <table v-else class="insider-table portfolio-table">
        <thead>
          <tr>
            <th>Ticker</th>
            <th>{{ t('watchlist.company') }}</th>
            <th>{{ t('watchlist.currentPrice') }}</th>
            <th>{{ t('watchlist.change') }}</th>
            <th></th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="item in quotes"
            :key="item.ticker"
            class="watchlist-view-row"
            :title="t('watchlist.openDetail', { ticker: item.ticker })"
            @click="emit('select', item.ticker)"
          >
            <td><span class="watch-ticker">{{ item.ticker }}</span></td>
            <td class="watchlist-name">{{ names[item.ticker] ?? '–' }}</td>
            <td>{{ sym(item.currency) }}{{ item.current_price.toFixed(2) }}</td>
            <td :class="item.change_percent >= 0 ? 'pos' : 'neg'">
              {{ item.change_percent >= 0 ? '+' : '' }}{{ item.change_percent.toFixed(2) }}%
            </td>
            <td><span class="watch-arrow">›</span></td>
            <td>
              <button class="btn-remove" @click.stop="remove(item.ticker)">×</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
