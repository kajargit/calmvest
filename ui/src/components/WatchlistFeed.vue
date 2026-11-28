<script setup lang="ts">
import PageHeader from './PageHeader.vue'
import { ref, onMounted, computed } from 'vue'
import { getWatchlistNews } from '../api'
import { t, intlLocale } from '../i18n'


const emit = defineEmits<{ select: [ticker: string] }>()

interface FeedItem {
  ticker: string
  headline: string
  summary: string
  url: string
  source: string
  datetime: number
}

const items = ref<FeedItem[]>([])
const loading = ref(true)
const error = ref('')
const filterTicker = ref('all')

onMounted(async () => {
  try {
    items.value = await getWatchlistNews()
  } catch {
    error.value = t('watchlist.newsFailed')
  } finally {
    loading.value = false
  }
})

const tickers = computed(() => ['all', ...new Set(items.value.map(i => i.ticker))])

const filtered = computed(() =>
  filterTicker.value === 'all' ? items.value : items.value.filter(i => i.ticker === filterTicker.value)
)

const grouped = computed(() => {
  const map = new Map<string, FeedItem[]>()
  for (const item of filtered.value) {
    const day = new Date(item.datetime * 1000).toISOString().slice(0, 10)
    const list = map.get(day) || []
    list.push(item)
    map.set(day, list)
  }
  return map
})

const today = new Date().toISOString().slice(0, 10)

function fmtDate(d: string) {
  if (d === today) return t('watchlist.today')
  const date = new Date(d + 'T12:00:00')
  return date.toLocaleDateString(intlLocale.value, { weekday: 'long', day: 'numeric', month: 'long' })
}

function fmtTime(ts: number) {
  return new Date(ts * 1000).toLocaleTimeString(intlLocale.value, { hour: '2-digit', minute: '2-digit' })
}
</script>

<template>
  <div class="feed-view">
    <PageHeader :title="t('watchlist.feedTitle')" icon="newspaper" :description="t('watchlist.feedDescription')" />
    <div class="panel">

    <div class="econ-filters">
      <span class="sector-sort-label">{{ t('watchlist.tickerFilter') }}</span>
      <button
        v-for="ticker in tickers"
        :key="ticker"
        :class="['sector-sort-btn', filterTicker === ticker ? 'active' : '']"
        @click="filterTicker = ticker"
      >{{ ticker === 'all' ? t('shared.all') : ticker }}</button>
    </div>

    <div v-if="loading" class="loading">{{ t('watchlist.loadingNews') }}</div>
    <p v-else-if="error" class="error-text">{{ error }}</p>
    <p v-else-if="grouped.size === 0" class="sector-note">{{ t('watchlist.noNews') }}</p>

    <div v-else class="feed-list">
      <div v-for="[date, dayItems] in grouped" :key="date" class="feed-day">
        <div class="econ-date" :class="date === today ? 'econ-date--today' : ''">
          {{ fmtDate(date) }}
        </div>
        <div class="feed-items">
          <a
            v-for="(item, i) in dayItems"
            :key="i"
            :href="item.url"
            target="_blank"
            rel="noopener"
            class="feed-item"
          >
            <div class="feed-item-top">
              <span class="feed-ticker" @click.prevent="emit('select', item.ticker)">{{ item.ticker }}</span>
              <span class="feed-source">{{ item.source }}</span>
              <span class="feed-time">{{ fmtTime(item.datetime) }}</span>
            </div>
            <div class="feed-headline">{{ item.headline }}</div>
            <div v-if="item.summary" class="feed-summary">{{ item.summary }}</div>
          </a>
        </div>
      </div>
    </div>
    </div>
  </div>
</template>
