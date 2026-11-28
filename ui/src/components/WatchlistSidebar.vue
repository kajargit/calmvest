<script setup lang="ts">
import { t } from '../i18n'
import { computed, onMounted } from 'vue'
import { watchlistQuotes, watchlistLoading, loadWatchlist } from '../composables/useWatchlist'


defineProps<{ active: string }>()
const emit = defineEmits<{ select: [ticker: string]; manage: [] }>()

const sorted = computed(() => [...watchlistQuotes.value].sort((a, b) => b.change_percent - a.change_percent))

function sym(currency: string) {
  return currency === 'EUR' ? '€' : currency === 'GBP' ? '£' : '$'
}

onMounted(loadWatchlist)
</script>

<template>
  <aside class="context-panel" :aria-label="t('watchlist.title')">
    <div class="context-panel-head">
      <span class="context-panel-title">{{ t('watchlist.title') }}</span>
      <span class="context-panel-count">{{ watchlistQuotes.length }}</span>
      <button class="context-panel-link" @click="emit('manage')">{{ t('watchlist.manage') }}</button>
    </div>
    <div v-if="watchlistLoading && !watchlistQuotes.length" class="loading-small">{{ t('shared.loading') }}</div>
    <ul class="watch-list">
      <li v-for="item in sorted" :key="item.ticker">
        <button
          :class="['watch-item', { active: item.ticker === active }]"
          :aria-current="item.ticker === active ? 'true' : undefined"
          @click="emit('select', item.ticker)"
        >
          <span class="watch-ticker">{{ item.ticker }}</span>
          <span class="watch-price">{{ sym(item.currency) }}{{ item.current_price.toFixed(2) }}</span>
          <span :class="['watch-change', item.change_percent >= 0 ? 'pos' : 'neg']">
            {{ item.change_percent >= 0 ? '+' : '' }}{{ item.change_percent.toFixed(2) }}%
          </span>
        </button>
      </li>
    </ul>
  </aside>
</template>
