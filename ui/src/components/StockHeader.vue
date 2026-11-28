<script setup lang="ts">
import { t } from '../i18n'
import { ref, onMounted } from 'vue'
import type { StockQuote, PriceTarget } from '../types'
import { getMovement, getPriceTarget } from '../api'

const props = defineProps<{ quote: StockQuote; inWatchlist: boolean }>()
defineEmits<{ addToWatchlist: [] }>()

const explanation = ref('')
const loadingMovement = ref(false)
const showExplanation = ref(false)
const priceTarget = ref<PriceTarget | null>(null)

const isBigMove = Math.abs(props.quote.change_percent) >= 1.5

async function fetchMovement() {
  if (explanation.value) { showExplanation.value = !showExplanation.value; return }
  loadingMovement.value = true
  try {
    const data = await getMovement(props.quote.ticker)
    explanation.value = data.explanation
    showExplanation.value = true
  } finally {
    loadingMovement.value = false
  }
}

onMounted(async () => {
  try {
    priceTarget.value = await getPriceTarget(props.quote.ticker)
  } catch {
    // Baltic stocks or no data — silent fail
  }
})

function targetDiff(mean: number) {
  const diff = ((mean - props.quote.current_price) / props.quote.current_price) * 100
  return { pct: diff, pos: diff >= 0 }
}
</script>

<template>
  <div class="stock-header">
    <div class="stock-name">
      <span class="ticker-badge">{{ quote.ticker }}</span>
      <button v-if="!inWatchlist" @click="$emit('addToWatchlist')" class="btn-add-watchlist">{{ t('stockView.addToWatchlist') }}</button>
      <span v-else class="in-watchlist-badge">{{ t('stockView.inWatchlist') }}</span>
    </div>
    <div class="price-row">
      <span class="current-price">${{ quote.current_price.toFixed(2) }}</span>
      <span :class="['price-change', quote.change >= 0 ? 'pos' : 'neg']">
        {{ quote.change >= 0 ? '+' : '' }}{{ quote.change.toFixed(2) }}
        ({{ quote.change_percent >= 0 ? '+' : '' }}{{ quote.change_percent.toFixed(2) }}%)
      </span>
      <button
        :class="['btn-movement', isBigMove ? 'btn-movement--alert' : '']"
        @click="fetchMovement"
        :disabled="loadingMovement"
      >
        {{ loadingMovement ? t('shared.loading') : t('stockView.whyMoving') }}
      </button>
    </div>

    <div v-if="priceTarget" class="price-target-row">
      <span class="price-target-label">{{ t('stockView.analystTarget') }}</span>
      <span class="price-target-mean">${{ priceTarget.mean.toFixed(2) }}</span>
      <span :class="['price-target-diff', targetDiff(priceTarget.mean).pos ? 'pos' : 'neg']">
        {{ t('stockView.fromCurrent', { pct: (targetDiff(priceTarget.mean).pos ? '+' : '') + targetDiff(priceTarget.mean).pct.toFixed(1) }) }}
      </span>
      <span v-if="priceTarget.low && priceTarget.high" class="price-target-range">
        ${{ priceTarget.low.toFixed(0) }} – ${{ priceTarget.high.toFixed(0) }}
      </span>
    </div>

    <div v-if="showExplanation" class="movement-explanation">
      {{ explanation }}
    </div>
    <div class="price-details">
      <span>{{ t('stockView.open') }} <strong>${{ quote.open.toFixed(2) }}</strong></span>
      <span>{{ t('stockView.dayHigh') }} <strong>${{ quote.high.toFixed(2) }}</strong></span>
      <span>{{ t('stockView.dayLow') }} <strong>${{ quote.low.toFixed(2) }}</strong></span>
      <span>{{ t('stockView.prevClose') }} <strong>${{ quote.prev_close.toFixed(2) }}</strong></span>
    </div>
  </div>
</template>
