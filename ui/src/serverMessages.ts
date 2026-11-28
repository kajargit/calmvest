import { i18n, intlLocale, t, type MessageKey } from './i18n'

export interface ServerMessage {
  code: string
  params: Record<string, unknown>
}

export function isServerMessage(value: unknown): value is ServerMessage {
  return typeof value === 'object' && value !== null && typeof (value as ServerMessage).code === 'string'
}

function number(value: unknown, decimals: number) {
  return Number(value).toLocaleString(intlLocale.value, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
}

function metalName(metal: unknown) {
  return metal === 'gold' ? t('portfolio.gold') : metal === 'silver' ? t('portfolio.silver') : String(metal)
}

const PROVIDER_NAMES: Record<string, string> = { finnhub: 'Finnhub', anthropic: 'Anthropic' }

export function providerName(provider: unknown): string {
  return PROVIDER_NAMES[String(provider)] ?? String(provider)
}

function limitLabel(field: unknown) {
  const key = `agentLimits.${String(field)}.label`
  return i18n.global.te(key) ? t(key as MessageKey) : String(field)
}

function formatParam(name: string, value: unknown): string {
  if (name.endsWith('_eur')) return `${number(value, 2)} €`
  if (name.endsWith('_pct')) return `${Number(value).toLocaleString(intlLocale.value, { maximumFractionDigits: 2 })} %`
  if (name === 'violations' && Array.isArray(value)) return value.map(v => messageText(v as ServerMessage)).join('; ')
  if (name === 'error' && isServerMessage(value)) return messageText(value)
  if (name === 'field') return limitLabel(value)
  if (name === 'provider') return providerName(value)
  if (name === 'metals' && Array.isArray(value)) return value.map(metalName).join(', ')
  if (Array.isArray(value)) return value.join(', ')
  if (value === '' || value === null || value === undefined) return '—'
  return String(value)
}

export function messageText(message: ServerMessage | string): string {
  if (typeof message === 'string') return message
  if (message.code === 'legacy') return String(message.params.text ?? '')
  const params = message.params ?? {}
  const named: Record<string, string> = Object.fromEntries(Object.entries(params).map(([k, v]) => [k, formatParam(k, v)]))
  if (message.code === 'analysis_price_missing') {
    named.items = [formatParam('symbols', params.symbols ?? []), formatParam('metals', params.metals ?? [])].filter(s => s && s !== '—').join(', ')
  }
  const key = `serverMessages.${message.code}`
  return i18n.global.te(key) ? t(key as MessageKey, named) : message.code
}
