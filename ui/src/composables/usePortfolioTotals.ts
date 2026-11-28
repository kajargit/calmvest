import { t } from '../i18n'
import type { BrokerAccount, ForexRates } from '../types'

export type Holding = { currency: string; current_value: number | null; cost_basis: number }
export type Totals = { value: number | null; cost: number | null; pricedCost: number | null; cash: number | null; missing: number }

export function convertCurrency(value: number, from: string, to: string, rates: ForexRates | null): number | null {
  if (from === to) return value
  if (!rates) return null
  if (from === 'USD' && to === 'EUR') return rates.EURUSD ? value / rates.EURUSD : null
  if (from === 'EUR' && to === 'USD') return rates.EURUSD ? value * rates.EURUSD : null
  if (from === 'GBP' && to === 'USD') return rates.GBPUSD ? value * rates.GBPUSD : null
  if (from === 'USD' && to === 'GBP') return rates.GBPUSD ? value / rates.GBPUSD : null
  if (from === 'GBP' && to === 'EUR') return rates.GBPEUR ? value * rates.GBPEUR : null
  if (from === 'EUR' && to === 'GBP') return rates.GBPEUR ? value / rates.GBPEUR : null
  return null
}

function sumConverted(items: Holding[], pick: (item: Holding) => number, to: string, rates: ForexRates | null): number | null {
  let total = 0
  for (const item of items) {
    const v = convertCurrency(pick(item), item.currency, to, rates)
    if (v === null) return null
    total += v
  }
  return total
}

export function totals(items: Holding[], to: string, rates: ForexRates | null): Totals {
  const priced = items.filter(item => item.current_value !== null)
  return {
    value: sumConverted(priced, item => item.current_value!, to, rates),
    cost: sumConverted(items, item => item.cost_basis, to, rates),
    pricedCost: sumConverted(priced, item => item.cost_basis, to, rates),
    cash: 0,
    missing: items.length - priced.length,
  }
}

export function addTotals(a: Totals, b: Totals): Totals {
  const add = (x: number | null, y: number | null) => (x === null || y === null ? null : x + y)
  return {
    value: add(a.value, b.value),
    cost: add(a.cost, b.cost),
    pricedCost: add(a.pricedCost, b.pricedCost),
    cash: add(a.cash, b.cash),
    missing: a.missing + b.missing,
  }
}

export function pnlOf(t: Totals): number | null {
  return t.value !== null && t.pricedCost !== null && t.cash !== null ? t.value - t.cash - t.pricedCost : null
}

export function pnlPctOf(t: Totals): number | null {
  const pnl = pnlOf(t)
  return pnl !== null && t.pricedCost ? (pnl / t.pricedCost) * 100 : null
}

export function missingNote(count: number): string {
  return count === 1 ? t('portfolioTotals.missingOne') : t('portfolioTotals.missingMany', { count })
}

export function accountTotals(account: BrokerAccount, to: string, rates: ForexRates | null): Totals {
  const holdings = account.positions.map(p => ({ currency: p.currency, current_value: p.market_value, cost_basis: p.avg_cost * p.quantity }))
  const positions = totals(holdings, to, rates)
  let cash: number | null = 0
  for (const [currency, amount] of Object.entries(account.cash)) {
    const converted = convertCurrency(amount, currency, to, rates)
    cash = cash === null || converted === null ? null : cash + converted
  }
  return {
    ...positions,
    value: positions.value === null || cash === null ? null : positions.value + cash,
    cash,
  }
}

export type BrokerState = 'loading' | 'ok' | 'none' | 'unavailable'

export function brokerStateFromStatus(status: number | null): BrokerState {
  return status === 404 ? 'none' : 'unavailable'
}
