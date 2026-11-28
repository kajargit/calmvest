import common from './common'
import setup from './setup'
import learn from './learn'
import audit from './audit'
import aiSuggestion from './aiSuggestion'
import strategy from './strategy'
import limits from './limits'
import orders from './orders'
import proposals from './proposals'
import serverMessages from './serverMessages'
import agent from './agent'
import company from './company'
import agentModels from './agentModels'
import orderStatus from './orderStatus'
import agentLimits from './agentLimits'
import tools from './tools'
import calendars from './calendars'
import metrics from './metrics'
import stockView from './stockView'
import sectors from './sectors'
import watchlist from './watchlist'
import portfolio from './portfolio'
import portfolioTotals from './portfolioTotals'
import dashboard from './dashboard'
import stock from './stock'
import shared from './shared'
import settings from './settings'

export const messagesEt = {
  ...common.et,
  setup: setup.et,
  learn: learn.et,
  audit: audit.et,
  aiSuggestion: aiSuggestion.et,
  strategy: strategy.et,
  limits: limits.et,
  orders: orders.et,
  proposals: proposals.et,
  serverMessages: serverMessages.et,
  agent: agent.et,
  company: company.et,
  agentModels: agentModels.et,
  orderStatus: orderStatus.et,
  agentLimits: agentLimits.et,
  tools: tools.et,
  calendars: calendars.et,
  metrics: metrics.et,
  stockView: stockView.et,
  sectors: sectors.et,
  watchlist: watchlist.et,
  portfolio: portfolio.et,
  portfolioTotals: portfolioTotals.et,
  dashboard: dashboard.et,
  stock: stock.et,
  shared: shared.et,
  settings: settings.et,
}

export type Messages = typeof messagesEt

export const messagesEn: Messages = {
  ...common.en,
  setup: setup.en,
  learn: learn.en,
  audit: audit.en,
  aiSuggestion: aiSuggestion.en,
  strategy: strategy.en,
  limits: limits.en,
  orders: orders.en,
  proposals: proposals.en,
  serverMessages: serverMessages.en,
  agent: agent.en,
  company: company.en,
  agentModels: agentModels.en,
  orderStatus: orderStatus.en,
  agentLimits: agentLimits.en,
  tools: tools.en,
  calendars: calendars.en,
  metrics: metrics.en,
  stockView: stockView.en,
  sectors: sectors.en,
  watchlist: watchlist.en,
  portfolio: portfolio.en,
  portfolioTotals: portfolioTotals.en,
  dashboard: dashboard.en,
  stock: stock.en,
  shared: shared.en,
  settings: settings.en,
}
