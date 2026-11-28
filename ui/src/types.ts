import type { ServerMessage } from './serverMessages'
export interface StockQuote {
  ticker: string
  current_price: number
  change: number
  change_percent: number
  high: number
  low: number
  open: number
  prev_close: number
  currency: string
}

export interface NewsItem {
  id: number
  headline: string
  summary: string
  url: string
  source: string
  datetime: number
  image?: string
}

export interface NewsWithAnalysis {
  news: NewsItem[]
  ai_summary: string
  sentiment: 'positive' | 'negative' | 'neutral'
}

export interface StockAnalysis {
  ticker: string
  trend: 'up' | 'down' | 'sideways'
  sentiment: 'positive' | 'negative' | 'neutral'
  rsi?: number
  summary: string
  risks: string
  recommendation: string
}

export interface EarningsEvent {
  ticker: string
  date: string
  hour?: string
  eps_estimate?: number
  eps_actual?: number
  revenue_estimate?: number
  revenue_actual?: number
  quarter?: number
  year?: number
}

export interface Dividend {
  ticker: string
  ex_date: string
  pay_date?: string
  declaration_date?: string
  amount: number
  currency?: string
}

export interface InsiderTransaction {
  name: string
  transaction_date: string
  change: number
  shares_after?: number
  transaction_price?: number
  transaction_code: string
}

export interface KeyMetrics {
  pe?: number
  eps?: number
  pb?: number
  dividend_yield?: number
  revenue_growth?: number
  gross_margin?: number
  net_margin?: number
  roe?: number
  week_52_high?: number
  week_52_low?: number
}

export interface CompanyProfile {
  ticker: string
  name: string
  industry?: string
  exchange?: string
  website?: string
  logo?: string
  market_cap?: number
  currency?: string
}

export interface ForexRates {
  EURUSD: number | null
  GBPUSD: number | null
  GBPEUR: number | null
}

export interface PortfolioPosition {
  id: string
  ticker: string
  shares: number
  avg_price: number
  current_price: number | null
  current_value: number | null
  cost_basis: number
  pnl: number | null
  pnl_percent: number | null
  currency: string
}

export interface IPOEvent {
  date: string
  name: string
  symbol?: string
  exchange?: string
  status?: string
  price?: string
  shares?: number
  total_value?: number
}

export interface MetalPosition {
  id: string
  metal: 'gold' | 'silver'
  amount: number
  unit: 'g' | 'oz'
  avg_price: number
  currency: string
  current_price: number | null
  current_value: number | null
  cost_basis: number
  pnl: number | null
  pnl_percent: number | null
}

export interface MetalPrices {
  gold_usd_oz: number | null
  gold_eur_oz: number | null
  gold_usd_g: number | null
  gold_eur_g: number | null
  silver_usd_oz: number | null
  silver_eur_oz: number | null
  silver_usd_g: number | null
  silver_eur_g: number | null
}

export interface SectorData {
  name: string
  etf: string
  price: number
  change_percent: number
  week_percent: number
}

export interface PriceTarget {
  mean: number
  high?: number
  low?: number
  median?: number
}

export interface CurrentUser {
  id: number
  username: string
  language: 'et' | 'en'
}

export interface BrokerPosition {
  symbol: string
  sec_type: string
  currency: string
  quantity: number
  avg_cost: number
  market_price: number | null
  market_value: number | null
  unrealized_pnl: number | null
}

export interface BrokerMode {
  mode: string
}

export interface BrokerConnection {
  host: string
  port: number
  client_id: number
  account_id: string
}

export interface BrokerAccount {
  account: string
  mode: string
  cash: Record<string, number>
  net_liquidation: Record<string, number>
  positions: BrokerPosition[]
}

export type AppView = 'dashboard' | 'stocks' | 'agent' | 'portfolio' | 'news' | 'sectors' | 'calendars' | 'tools' | 'learn' | 'about' | 'settings'

export type IconName =
  | 'home' | 'bot' | 'briefcase' | 'trending' | 'newspaper' | 'pie'
  | 'calendar' | 'calculator' | 'book' | 'info' | 'plus' | 'logout'
  | 'layers' | 'activity' | 'flag' | 'percent' | 'globe' | 'alert' | 'gauge' | 'eye' | 'settings'

export interface MarketIndex {
  name: string
  ticker: string
  change_percent: number
}

export interface FearGreed {
  score: number
  label: string
  vix: number
  vix_score: number
  momentum_score: number
  breadth_score: number
}

export interface WatchlistNewsItem {
  ticker: string
  headline: string
  summary: string
  url: string
  source: string
  datetime: number
}

export interface AgentLimitValues {
  budget_total_eur: number
  monthly_max_eur: number
  trade_max_eur: number
  max_position_pct: number
  max_trades_per_day: number
  max_price_deviation_pct: number
}

export interface AgentSettings extends AgentLimitValues {
  kill_switch: boolean
  caps: { total_eur: number; monthly_eur: number; trade_eur: number }
}

export interface StrategyTarget {
  symbol: string
  target_pct: number
}

export interface AgentStrategy {
  amount_per_proposal_eur: number
  targets: StrategyTarget[]
}

export type ProposalStatus = 'pending' | 'blocked' | 'rejected' | 'expired' | 'confirmed'

export interface SkippedTarget {
  symbol: string
  currency: string
  limit_price: number
  gap_eur: number
}

export interface AgentProposal {
  id: number
  created_at: string
  expires_at: string
  decided_at: string | null
  trigger: string
  status: ProposalStatus
  symbol: string | null
  primary_exchange: string | null
  currency: string | null
  quantity: number | null
  limit_price: number | null
  last_price: number | null
  fx_to_eur: number | null
  amount_eur: number | null
  reason: ServerMessage | null
  violations: ServerMessage[]
  skipped: SkippedTarget[]
}

export interface AgentOrder {
  id: number
  proposal_id: number
  created_at: string
  updated_at: string
  symbol: string
  primary_exchange: string
  currency: string
  quantity: number
  limit_price: number
  amount_eur: number
  ib_order_id: number | null
  status: string
  filled_quantity: number
  avg_fill_price: number | null
  message: string
}

export interface AllocationRequest {
  horizon_years: number
  risk_level: number
  bonds_allowed: boolean
  preferences: string
  deep_research: boolean
}

export interface SuggestionResearch {
  symbol: string
  name?: string | null
  industry?: string | null
  currency: string
  price: number | null
  pe?: number | null
  dividend_yield_pct?: number | null
  analysts?: { strongBuy?: number; buy?: number; hold?: number; sell?: number; strongSell?: number; period?: string } | null
  price_target?: { mean: number; low?: number | null; high?: number | null } | null
  news?: string[] | null
}

export interface AgentSuggestion {
  id: number
  created_at: string
  status: 'pending' | 'applied' | 'discarded'
  model: string
  answers: AllocationRequest
  candidates: { symbol: string; reason: string }[]
  dropped: { symbol: string; reason: ServerMessage }[]
  research: SuggestionResearch[]
  web_notes: string | null
  targets: { symbol: string; target_pct: number; reason: string }[]
  summary: string
  risks: string[]
}

export type ApiKeyProvider = 'finnhub' | 'anthropic'

export interface ApiKeyStatus {
  provider: ApiKeyProvider
  configured: boolean
  last4: string | null
  updated_at: string | null
}

export interface AgentAutomation {
  auto_proposals: boolean
}

export interface AgentAuditEntry {
  id: number
  created_at: string
  event: string
  details: Record<string, unknown>
}
