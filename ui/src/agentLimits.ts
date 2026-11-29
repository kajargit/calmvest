import axios from 'axios'
import type { AgentLimitValues, AgentSettings } from './types'
import { intlLocale, t, type MessageKey } from './i18n'
import { isServerMessage, messageText } from './serverMessages'

export type LimitKey = keyof AgentLimitValues

export interface LimitField {
  key: LimitKey
  readonly label: string
  unit: '€' | '%' | 'tk'
  readonly hint: string
  cap?: keyof AgentSettings['caps']
  integer?: boolean
  max?: number
}

function field(key: LimitKey, rest: Omit<LimitField, 'key' | 'label' | 'hint'>): LimitField {
  return {
    key,
    get label() { return t(`agentLimits.${key}.label`) },
    get hint() { return t(`agentLimits.${key}.hint`) },
    ...rest,
  }
}

export const LIMIT_FIELDS: LimitField[] = [
  field('budget_total_eur', { unit: '€', cap: 'total_eur' }),
  field('monthly_max_eur', { unit: '€', cap: 'monthly_eur' }),
  field('trade_max_eur', { unit: '€', cap: 'trade_eur' }),
  field('max_position_pct', { unit: '%', max: 100 }),
  field('max_trades_per_day', { unit: 'tk', integer: true }),
  field('max_price_deviation_pct', { unit: '%', max: 100 }),
]

export function pickLimits(settings: AgentSettings): AgentLimitValues {
  return Object.fromEntries(LIMIT_FIELDS.map(f => [f.key, settings[f.key]])) as unknown as AgentLimitValues
}

export function fmtLimit(value: number, unit: LimitField['unit']) {
  const number = value.toLocaleString(intlLocale.value, { maximumFractionDigits: 2 })
  return unit === 'tk' ? number : `${number} ${unit}`
}

export function apiErrorMessage(e: unknown, fallback: MessageKey): string {
  if (axios.isAxiosError(e)) {
    const detail = e.response?.data?.detail
    if (isServerMessage(detail)) return messageText(detail)
    if (typeof detail === 'string') return messageText({ code: detail, params: {} })
  }
  return t(fallback)
}
