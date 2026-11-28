import { t, intlLocale } from './i18n'
const ORDER_TONES = {
  Submitting: 'pending',
  PendingSubmit: 'pending',
  ApiPending: 'pending',
  PreSubmitted: 'pending',
  Submitted: 'pending',
  PendingCancel: 'warn',
  Filled: 'ok',
  Cancelled: 'warn',
  ApiCancelled: 'warn',
  Inactive: 'error',
  ValidationError: 'error',
  Error: 'error',
} as const

type KnownStatus = keyof typeof ORDER_TONES

function isKnownStatus(status: string): status is KnownStatus {
  return status in ORDER_TONES
}

const CURRENCY_SIGNS: Record<string, string> = { USD: '$', EUR: '€' }

export function fmtPrice(n: number, currency: string | null) {
  const sign = currency ? (CURRENCY_SIGNS[currency] ?? currency) : ''
  return `${n.toLocaleString(intlLocale.value, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${sign}`.trim()
}

export function orderStatus(status: string): { tone: string; label: string } {
  if (!isKnownStatus(status)) return { tone: 'warn', label: status }
  return { tone: ORDER_TONES[status], label: t(`orderStatus.${status}`) }
}
