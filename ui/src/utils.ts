import { intlLocale } from './i18n'

const NUMERIC_DATE: Intl.DateTimeFormatOptions = { day: '2-digit', month: '2-digit', year: 'numeric' }

export function fmtDate(date?: string | null): string {
  if (!date) return '—'
  const [y, m, d] = date.split('-')
  if (!y || !m || !d) return date
  return new Date(Number(y), Number(m) - 1, Number(d)).toLocaleDateString(intlLocale.value, NUMERIC_DATE)
}

export function fmtTimestamp(ts: number): string {
  return new Date(ts * 1000).toLocaleDateString(intlLocale.value, NUMERIC_DATE)
}
