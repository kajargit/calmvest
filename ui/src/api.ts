import axios from 'axios'
import type { StockQuote, NewsWithAnalysis, StockAnalysis, CompanyProfile, KeyMetrics, InsiderTransaction, Dividend, EarningsEvent, IPOEvent, PortfolioPosition, PriceTarget, SectorData, ForexRates, MetalPosition, MetalPrices, CurrentUser, BrokerAccount, BrokerConnection, BrokerMode, ApiKeyProvider, ApiKeyStatus, AgentAutomation, MarketIndex, FearGreed, WatchlistNewsItem, AgentSettings, AgentLimitValues, AgentAuditEntry, AgentStrategy, AgentProposal, AgentOrder, AgentSuggestion, AllocationRequest } from './types'
import { incrementLoading, decrementLoading } from './composables/useLoadingOverlay'
import { reportMissingApiKey } from './composables/useMissingApiKey'

const http = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' })

let onUnauthorized: () => void = () => {}

export const setUnauthorizedHandler = (handler: () => void) => { onUnauthorized = handler }

const isSessionExpired = (e: unknown) =>
  axios.isAxiosError(e) && e.response?.status === 401 && !e.config?.url?.startsWith('/auth/')

const backgroundHttp = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' })

http.interceptors.request.use(config => { incrementLoading(); return config })
http.interceptors.response.use(
  r => { decrementLoading(); return r },
  e => {
    decrementLoading()
    if (isSessionExpired(e)) onUnauthorized()
    reportMissingApiKey(e)
    return Promise.reject(e)
  }
)
backgroundHttp.interceptors.response.use(
  r => r,
  e => {
    if (isSessionExpired(e)) onUnauthorized()
    reportMissingApiKey(e)
    return Promise.reject(e)
  }
)

export const login = (username: string, password: string) =>
  http.post<CurrentUser>('/auth/login', { username, password }).then(r => r.data)

export const logout = () =>
  http.post('/auth/logout').then(() => undefined)

export const getMe = () =>
  http.get<CurrentUser>('/auth/me').then(r => r.data)

export const getSetupStatus = () =>
  http.get<{ needs_setup: boolean }>('/auth/setup').then(r => r.data)

export const createAccount = (username: string, password: string, language: CurrentUser['language']) =>
  http.post<CurrentUser>('/auth/setup', { username, password, language }).then(r => r.data)

export const saveLanguage = (language: CurrentUser['language']) =>
  http.put<CurrentUser>('/auth/me/language', { language }).then(r => r.data)

export const explainMetric = (ticker: string, metric: string, value: string) =>
  http.get<{ explanation: string }>(`/stocks/${ticker}/explain-metric`, { params: { metric, value } }).then(r => r.data)

export const getMovement = (ticker: string) =>
  http.get<{ explanation: string; change_percent: number }>(`/stocks/${ticker}/movement`).then(r => r.data)

export const getEarnings = (ticker: string) =>
  http.get<EarningsEvent[]>(`/stocks/${ticker}/earnings`).then(r => r.data)

export const getWatchlistEarnings = () =>
  http.get<EarningsEvent[]>('/watchlist/earnings').then(r => r.data)

export const getDividends = (ticker: string) =>
  http.get<Dividend[]>(`/stocks/${ticker}/dividends`).then(r => r.data)

export const getWatchlistNews = () =>
  http.get<any[]>('/watchlist/news').then(r => r.data)

export const getWatchlistDividends = () =>
  http.get<Dividend[]>('/watchlist/dividends').then(r => r.data)

export const getInsider = (ticker: string) =>
  http.get<InsiderTransaction[]>(`/stocks/${ticker}/insider`).then(r => r.data)

export const getPriceTarget = (ticker: string) =>
  http.get<PriceTarget>(`/stocks/${ticker}/price-target`).then(r => r.data)

export const getMetrics = (ticker: string) =>
  http.get<KeyMetrics>(`/stocks/${ticker}/metrics`).then(r => r.data)

export const getProfile = (ticker: string) =>
  http.get<CompanyProfile>(`/stocks/${ticker}/profile`).then(r => r.data)

export const getQuote = (ticker: string) =>
  http.get<StockQuote>(`/stocks/${ticker}/quote`).then(r => r.data)


export const getNews = (ticker: string, days = 7) =>
  http.get<NewsWithAnalysis>(`/stocks/${ticker}/news`, { params: { days } }).then(r => r.data)

export const getAnalysis = (ticker: string) =>
  http.get<StockAnalysis>(`/stocks/${ticker}/analysis`).then(r => r.data)

export const getWatchlist = () =>
  http.get<StockQuote[]>('/watchlist').then(r => r.data)

export const addToWatchlist = (ticker: string) =>
  http.post('/watchlist', { ticker }).then(r => r.data)

export const removeFromWatchlist = (ticker: string) =>
  http.delete(`/watchlist/${ticker}`).then(r => r.data)

export const getFearGreed = () =>
  http.get<FearGreed>('/market/fear-greed').then(r => r.data)

export const getSectors = () =>
  http.get<SectorData[]>('/market/sectors').then(r => r.data)

export const getMarketOverview = () =>
  http.get<{ text: string }>('/market/overview').then(r => r.data)

export const getIPOCalendar = () =>
  http.get<IPOEvent[]>('/ipo/calendar').then(r => r.data)

export const describeIPO = (name: string, symbol?: string, exchange?: string) =>
  http.get<{ description: string }>('/ipo/describe', { params: { name, symbol, exchange } }).then(r => r.data)

export const getPortfolio = () =>
  http.get<PortfolioPosition[]>('/portfolio').then(r => r.data)

export const addPosition = (ticker: string, shares: number, avg_price: number, currency: string) =>
  http.post('/portfolio', { ticker, shares, avg_price, currency }).then(r => r.data)

export const updatePosition = (id: string, ticker: string, shares: number, avg_price: number, currency: string) =>
  http.put(`/portfolio/${id}`, { ticker, shares, avg_price, currency }).then(r => r.data)

export const removePosition = (id: string) =>
  http.delete(`/portfolio/${id}`).then(r => r.data)

export const analyzePortfolio = () =>
  http.get<{ text: string }>('/portfolio/analyze').then(r => r.data)

export const getForexRate = () =>
  http.get<ForexRates>('/portfolio/forex').then(r => r.data)

export const getMetals = () =>
  http.get<MetalPosition[]>('/metals').then(r => r.data)

export const addMetal = (metal: string, amount: number, unit: string, avg_price: number, currency: string) =>
  http.post('/metals', { metal, amount, unit, avg_price, currency }).then(r => r.data)

export const updateMetal = (id: string, metal: string, amount: number, unit: string, avg_price: number, currency: string) =>
  http.put(`/metals/${id}`, { metal, amount, unit, avg_price, currency }).then(r => r.data)

export const removeMetal = (id: string) =>
  http.delete(`/metals/${id}`).then(r => r.data)

export const getMetalPrices = () =>
  http.get<MetalPrices>('/metals/prices').then(r => r.data)

export const getAgentSettings = () =>
  http.get<AgentSettings>('/agent/settings').then(r => r.data)

export const updateAgentSettings = (limits: AgentLimitValues, password?: string) =>
  http.put<AgentSettings>('/agent/settings', { ...limits, password: password || null }).then(r => r.data)

export const setKillSwitch = (active: boolean, password?: string) =>
  http.post<AgentSettings>('/agent/kill-switch', { active, password: password || null }).then(r => r.data)

export const getAgentStrategy = () =>
  http.get<AgentStrategy>('/agent/strategy').then(r => r.data)

export const updateAgentStrategy = (strategy: AgentStrategy) =>
  http.put<AgentStrategy>('/agent/strategy', strategy).then(r => r.data)

export const getAgentProposals = () =>
  http.get<AgentProposal[]>('/agent/proposals').then(r => r.data)

export const runAgentProposal = () =>
  http.post<AgentProposal>('/agent/proposals/run').then(r => r.data)

export const rejectAgentProposal = (id: number) =>
  http.post<AgentProposal>(`/agent/proposals/${id}/reject`).then(r => r.data)

export const confirmAgentProposal = (id: number, password?: string) =>
  http.post<AgentOrder>(`/agent/proposals/${id}/confirm`, password ? { password } : undefined).then(r => r.data)

export const getAgentOrders = () =>
  http.get<AgentOrder[]>('/agent/orders').then(r => r.data)

export const refreshAgentOrders = () =>
  http.post<AgentOrder[]>('/agent/orders/refresh').then(r => r.data)

export const getLatestAgentSuggestion = () =>
  http.get<AgentSuggestion | null>('/agent/strategy/suggestions/latest').then(r => r.data)

export const createAgentSuggestion = (request: AllocationRequest) =>
  http.post<AgentSuggestion>('/agent/strategy/suggestions', request).then(r => r.data)

export const applyAgentSuggestion = (id: number) =>
  http.post<AgentStrategy>(`/agent/strategy/suggestions/${id}/apply`).then(r => r.data)

export const discardAgentSuggestion = (id: number) =>
  http.post<AgentSuggestion>(`/agent/strategy/suggestions/${id}/discard`).then(r => r.data)

export const getAgentAudit = () =>
  http.get<AgentAuditEntry[]>('/agent/audit').then(r => r.data)

export const getBrokerAccount = () =>
  http.get<BrokerAccount>('/broker/account').then(r => r.data)

export const getApiKeys = () =>
  http.get<ApiKeyStatus[]>('/settings/api-keys').then(r => r.data)

export const updateApiKey = (provider: ApiKeyProvider, apiKey: string, password: string) =>
  http.put<ApiKeyStatus>(`/settings/api-keys/${provider}`, { api_key: apiKey, password }).then(r => r.data)

export const checkApiKey = (provider: ApiKeyProvider) =>
  http.post(`/settings/api-keys/${provider}/check`).then(() => undefined)

export const getAgentAutomation = () =>
  http.get<AgentAutomation>('/settings/agent').then(r => r.data)

export const updateAgentAutomation = (automation: AgentAutomation) =>
  http.put<AgentAutomation>('/settings/agent', automation).then(r => r.data)

export const getSettingsAudit = () =>
  http.get<AgentAuditEntry[]>('/settings/audit').then(r => r.data)

export const getBrokerMode = () =>
  http.get<BrokerMode>('/broker/mode').then(r => r.data)

export const getBrokerConnection = () =>
  http.get<BrokerConnection>('/broker/connection').then(r => r.data)

export const updateBrokerConnection = (connection: BrokerConnection, password: string) =>
  http.put<BrokerConnection>('/broker/connection', { ...connection, password }).then(r => r.data)

export const dashboardApi = {
  portfolio: () => backgroundHttp.get<PortfolioPosition[]>('/portfolio').then(r => r.data),
  metals: () => backgroundHttp.get<MetalPosition[]>('/metals').then(r => r.data),
  forex: () => backgroundHttp.get<ForexRates>('/portfolio/forex').then(r => r.data),
  brokerAccount: () => backgroundHttp.get<BrokerAccount>('/broker/account').then(r => r.data),
  fearGreed: () => backgroundHttp.get<FearGreed>('/market/fear-greed').then(r => r.data),
  indices: () => backgroundHttp.get<MarketIndex[]>('/market/indices').then(r => r.data),
  watchlist: () => backgroundHttp.get<StockQuote[]>('/watchlist').then(r => r.data),
  earnings: () => backgroundHttp.get<EarningsEvent[]>('/watchlist/earnings').then(r => r.data),
  dividends: () => backgroundHttp.get<Dividend[]>('/watchlist/dividends').then(r => r.data),
  news: () => backgroundHttp.get<WatchlistNewsItem[]>('/watchlist/news').then(r => r.data),
}
