<script setup lang="ts">
import { t } from './i18n'
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import LoginView from './components/LoginView.vue'
import AppRail from './components/AppRail.vue'
import WatchlistSidebar from './components/WatchlistSidebar.vue'
import StockHeader from './components/StockHeader.vue'
import CompanyProfileCard from './components/CompanyProfile.vue'
import NewsPanel from './components/NewsPanel.vue'
import AnalysisPanel from './components/AnalysisPanel.vue'
import KeyMetricsCard from './components/KeyMetrics.vue'
import InsiderTradingCard from './components/InsiderTrading.vue'
import DividendHistory from './components/DividendHistory.vue'
import EarningsPanel from './components/EarningsPanel.vue'
import ScrollToTop from './components/ScrollToTop.vue'
import IPODetail from './components/IPODetail.vue'
import CalendarsView from './components/CalendarsView.vue'
import PortfolioView from './components/PortfolioView.vue'
import WatchlistFeed from './components/WatchlistFeed.vue'
import ToolsView from './components/ToolsView.vue'
import SectorOverview from './components/SectorOverview.vue'
import AboutView from './components/AboutView.vue'
import LearnView from './components/LearnView.vue'
import WatchlistView from './components/WatchlistView.vue'
import AgentView from './components/AgentView.vue'
import DashboardView from './components/DashboardView.vue'
import SettingsView from './components/SettingsView.vue'
import type { AppView, StockQuote, NewsWithAnalysis, StockAnalysis, CompanyProfile, KeyMetrics, InsiderTransaction, Dividend, EarningsEvent, IPOEvent } from './types'
import { getQuote, getProfile, getNews, getAnalysis, getMetrics, getInsider, getDividends, getEarnings } from './api'
import { watchlistTickers, addTickerToWatchlist } from './composables/useWatchlist'
import { showOverlay, isStuck } from './composables/useLoadingOverlay'
import { currentUser, sessionChecked, checkSession, logout, accountJustCreated } from './composables/useAuth'
import { missingApiKey, clearMissingApiKey } from './composables/useMissingApiKey'
import { messageText } from './serverMessages'


const view = ref<AppView>('dashboard')
const activeTicker = ref('')
const activeIPO = ref<IPOEvent | null>(null)

const quote = ref<StockQuote | null>(null)
const profile = ref<CompanyProfile | null>(null)
const news = ref<NewsWithAnalysis | null>(null)
const analysis = ref<StockAnalysis | null>(null)
const metrics = ref<KeyMetrics | null>(null)
const insider = ref<InsiderTransaction[] | null>(null)
const dividends = ref<Dividend[] | null>(null)
const earnings = ref<EarningsEvent[] | null>(null)
const loadingBase = ref(false)
const loadingSecondary = ref(false)
const error = ref('')
const activeSection = ref('naitajad')

const tabs = [
  { id: 'naitajad', label: 'metrics' },
  { id: 'analyys', label: 'analysis' },
  { id: 'tulemused', label: 'earnings' },
  { id: 'dividendid', label: 'dividends' },
  { id: 'insider', label: 'insider' },
  { id: 'uudised', label: 'news' },
] as const

function scrollTo(id: string) {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

let observer: IntersectionObserver | null = null

function setupObserver() {
  observer?.disconnect()
  observer = new IntersectionObserver(
    entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          activeSection.value = entry.target.id
          break
        }
      }
    },
    { threshold: 0.2 }
  )
  tabs.forEach(t => {
    const el = document.getElementById(t.id)
    if (el) observer!.observe(el)
  })
}

const isInWatchlist = computed(() => watchlistTickers.value.includes(activeTicker.value))

async function addCurrentToWatchlist() {
  if (!activeTicker.value) return
  await addTickerToWatchlist(activeTicker.value)
}

function selectView(next: AppView) {
  view.value = next
  activeTicker.value = ''
  activeIPO.value = null
  error.value = ''
}

function onIPOSelect(ipo: IPOEvent) {
  activeIPO.value = ipo
}

async function loadTicker(ticker: string) {
  selectView('stocks')
  activeTicker.value = ticker
  loadingBase.value = true
  loadingSecondary.value = true
  error.value = ''
  quote.value = null
  profile.value = null
  news.value = null
  analysis.value = null
  metrics.value = null
  insider.value = null
  dividends.value = null
  earnings.value = null
  activeSection.value = 'naitajad'

  try {
    ;[quote.value, profile.value] = await Promise.all([
      getQuote(ticker),
      getProfile(ticker).catch(() => null),
    ])
  } catch {
    error.value = ticker
    loadingSecondary.value = false
    return
  } finally {
    loadingBase.value = false
  }

  Promise.all([
    getNews(ticker).then(d => { news.value = d }).catch(() => {}),
    getAnalysis(ticker).then(d => { analysis.value = d }).catch(() => {}),
    getMetrics(ticker).then(d => { metrics.value = d }).catch(() => {}),
    getInsider(ticker).then(d => { insider.value = d }).catch(() => {}),
    getDividends(ticker).then(d => { dividends.value = d }).catch(() => {}),
    getEarnings(ticker).then(d => { earnings.value = d }).catch(() => {}),
  ]).finally(() => {
    loadingSecondary.value = false
    setTimeout(setupObserver, 100)
  })
}

async function onLogout() {
  await logout()
}

watch(currentUser, user => {
  if (!user) {
    clearMissingApiKey()
    selectView('dashboard')
  } else if (accountJustCreated.value) {
    accountJustCreated.value = false
    selectView('settings')
  }
})

function openSettingsForMissingKey() {
  clearMissingApiKey()
  selectView('settings')
}

onMounted(checkSession)
onUnmounted(() => observer?.disconnect())
</script>

<template>
  <div class="app">
    <LoginView v-if="sessionChecked && !currentUser" />
    <div v-else-if="currentUser" class="app-body">
      <AppRail :active="view" :username="currentUser.username" @select="selectView" @logout="onLogout" />
      <WatchlistSidebar
        v-if="view === 'stocks' && activeTicker"
        :active="activeTicker"
        @select="loadTicker"
        @manage="selectView('stocks')"
      />

      <main class="main-content">
        <div v-if="missingApiKey" class="api-key-banner" role="alert">
          <span>{{ messageText({ code: 'api_key_missing', params: { provider: missingApiKey } }) }}</span>
          <button class="btn-primary" @click="openSettingsForMissingKey">{{ t('settings.openSettings') }}</button>
          <button class="api-key-banner-close" :aria-label="t('settings.dismiss')" @click="clearMissingApiKey()">×</button>
        </div>
        <Transition name="overlay-fade">
          <div v-if="showOverlay" class="loading-overlay">
            <div class="loading-spinner"></div>
            <p v-if="isStuck" class="loading-overlay-msg">{{ t('shared.backendNotResponding') }}</p>
          </div>
        </Transition>

        <DashboardView v-if="view === 'dashboard'" @select="selectView" @open-ticker="loadTicker" />
        <AboutView v-else-if="view === 'about'" />
        <SettingsView v-else-if="view === 'settings'" />
        <AgentView v-else-if="view === 'agent'" @select="selectView" />
        <PortfolioView v-else-if="view === 'portfolio'" />
        <WatchlistFeed v-else-if="view === 'news'" @select="loadTicker" />
        <SectorOverview v-else-if="view === 'sectors'" @select="loadTicker" />
        <ToolsView v-else-if="view === 'tools'" />
        <LearnView v-else-if="view === 'learn'" @select="selectView" />
        <template v-else-if="view === 'calendars'">
          <IPODetail v-if="activeIPO" :ipo="activeIPO" />
          <CalendarsView v-else @ipo-select="onIPOSelect" />
        </template>
        <WatchlistView v-else-if="!activeTicker" @select="loadTicker" />

        <template v-else>
          <div v-if="loadingBase" class="loading">{{ t('shared.loadingData') }}</div>
          <div v-else-if="error" class="error-text">{{ t('shared.tickerNotFound', { ticker: error }) }}</div>
          <template v-else-if="quote">
            <CompanyProfileCard v-if="profile" :profile="profile" />
            <StockHeader :quote="quote" :in-watchlist="isInWatchlist" @add-to-watchlist="addCurrentToWatchlist" />

            <nav class="anchor-tabs">
              <button
                v-for="tab in tabs"
                :key="tab.id"
                :class="['anchor-tab', { active: activeSection === tab.id }]"
                @click="scrollTo(tab.id)"
              >{{ t(`stock.tabs.${tab.label}`) }}</button>
            </nav>

            <div id="naitajad"><KeyMetricsCard v-if="metrics" :data="metrics" :ticker="activeTicker" /></div>
            <div id="analyys"><AnalysisPanel v-if="analysis" :data="analysis" /></div>
            <div id="tulemused"><EarningsPanel v-if="earnings" :data="earnings" /></div>
            <div id="dividendid"><DividendHistory v-if="dividends" :data="dividends" /></div>
            <div id="insider"><InsiderTradingCard v-if="insider" :data="insider" /></div>
            <div id="uudised"><NewsPanel v-if="news" :data="news" /></div>
            <div v-if="loadingSecondary && !news" class="loading">{{ t('shared.loading') }}</div>
          </template>
        </template>
      </main>
    </div>
    <ScrollToTop />
  </div>
</template>
