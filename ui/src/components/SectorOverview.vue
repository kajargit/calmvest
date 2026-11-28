<script setup lang="ts">
import PageHeader from './PageHeader.vue'
import { ref, onMounted, computed } from 'vue'
import type { SectorData } from '../types'
import { getSectors, getMarketOverview, getFearGreed } from '../api'
import HelpPopover from './HelpPopover.vue'
import { t, intlLocale } from '../i18n'
import { fearGreedLevel } from '../fearGreed'
import { sectorName } from '../sectorNames'


const emit = defineEmits<{ select: [ticker: string] }>()

const sectors = ref<SectorData[]>([])
const loading = ref(true)
const error = ref('')
const sortBy = ref<'change' | 'week' | 'name'>('change')
const overview = ref('')
const loadingOverview = ref(false)

const fearGreed = ref<{ score: number; label: string; vix: number; vix_score: number; momentum_score: number; breadth_score: number } | null>(null)

onMounted(async () => {
  try {
    const [s, fg] = await Promise.all([getSectors(), getFearGreed().catch(() => null)])
    sectors.value = s
    fearGreed.value = fg
  } catch {
    error.value = t('sectors.loadFailed')
  } finally {
    loading.value = false
  }
})

function sorted() {
  return [...sectors.value].sort((a, b) => {
    if (sortBy.value === 'change') return b.change_percent - a.change_percent
    if (sortBy.value === 'week') return b.week_percent - a.week_percent
    return sectorName(a.etf, a.name).localeCompare(sectorName(b.etf, b.name), intlLocale.value)
  })
}

async function fetchOverview() {
  if (overview.value) { overview.value = ''; return }
  loadingOverview.value = true
  try {
    const data = await getMarketOverview()
    overview.value = data.text
  } finally {
    loadingOverview.value = false
  }
}

function fmt(val: number) {
  return `${val >= 0 ? '+' : ''}${val.toFixed(2)}%`
}

const fgLevel = computed(() => fearGreedLevel(fearGreed.value?.score ?? 50))
</script>

<template>
  <div class="sector-overview-view">
    <PageHeader :title="t('sectors.title')" icon="pie" :description="t('sectors.description')">
      <div class="sector-sort">
        <span class="sector-sort-label">{{ t('sectors.sortBy') }}</span>
        <button :class="['sector-sort-btn', sortBy === 'change' ? 'active' : '']" @click="sortBy = 'change'">{{ t('sectors.day') }}</button>
        <button :class="['sector-sort-btn', sortBy === 'week' ? 'active' : '']" @click="sortBy = 'week'">{{ t('sectors.week') }}</button>
        <button :class="['sector-sort-btn', sortBy === 'name' ? 'active' : '']" @click="sortBy = 'name'">{{ t('sectors.name') }}</button>
      </div>
    </PageHeader>
    <div class="panel">

    <div v-if="fearGreed" :class="['fg-widget', `fg-widget--${fgLevel}`]">
      <div class="fg-left">
        <div class="fg-title">{{ t('sectors.sentiment') }} <HelpPopover :text="t('sectors.sentimentHelp')" /></div>
        <div class="fg-score">{{ fearGreed.score }}</div>
        <div class="fg-label">{{ t(`sectors.levels.${fgLevel}`) }}</div>
      </div>
      <div class="fg-right">
        <div class="fg-gauge-wrap">
          <div class="fg-gauge-track">
            <div class="fg-gauge-fill" :style="{ width: fearGreed.score + '%' }"></div>
            <div class="fg-gauge-marker" :style="{ left: fearGreed.score + '%' }"></div>
          </div>
          <div class="fg-gauge-labels">
            <span>{{ t('sectors.fear') }}</span><span>{{ t('sectors.neutral') }}</span><span>{{ t('sectors.greed') }}</span>
          </div>
        </div>
        <div class="fg-components">
          <div class="fg-comp">
            <span class="fg-comp-label">VIX {{ fearGreed.vix }}</span>
            <div class="fg-comp-bar"><div :style="{ width: fearGreed.vix_score + '%' }"></div></div>
          </div>
          <div class="fg-comp">
            <span class="fg-comp-label">Momentum</span>
            <div class="fg-comp-bar"><div :style="{ width: fearGreed.momentum_score + '%' }"></div></div>
          </div>
          <div class="fg-comp">
            <span class="fg-comp-label">{{ t('sectors.breadth') }}</span>
            <div class="fg-comp-bar"><div :style="{ width: fearGreed.breadth_score + '%' }"></div></div>
          </div>
        </div>
      </div>
    </div>

    <p class="sector-note">{{ t('sectors.note') }}</p>

    <button class="btn-overview" :disabled="loadingOverview" @click="fetchOverview">
      {{ loadingOverview ? t('shared.loading') : overview ? t('sectors.closeOverview') : t('sectors.aiOverview') }}
    </button>

    <div v-if="overview" class="market-overview-panel">
      <p v-for="(para, i) in overview.split('\n\n')" :key="i">{{ para }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('sectors.loadingSectors') }}</div>
    <p v-else-if="error" class="error-text">{{ error }}</p>

    <div v-else class="sector-grid">
      <div
        v-for="s in sorted()"
        :key="s.etf"
        class="sector-card"
        :class="s.change_percent >= 0 ? 'sector-card--pos' : 'sector-card--neg'"
        @click="emit('select', s.etf)"
        :title="t('sectors.openDetail', { etf: s.etf })"
      >
        <div class="sector-name">{{ sectorName(s.etf, s.name) }}</div>
        <div class="sector-etf">{{ s.etf }}</div>
        <div :class="['sector-change', s.change_percent >= 0 ? 'pos' : 'neg']">
          {{ fmt(s.change_percent) }}
        </div>
        <div class="sector-week">
          <span class="sector-week-label">{{ t('sectors.weekLabel') }}</span>
          <span :class="s.week_percent >= 0 ? 'pos' : 'neg'">{{ fmt(s.week_percent) }}</span>
        </div>
        <div class="sector-price">${{ s.price.toFixed(2) }}</div>
      </div>
    </div>
    </div>
  </div>
</template>
