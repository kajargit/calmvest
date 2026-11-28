import { i18n } from './i18n'
import type { Messages } from './i18n/messages'

type SectorEtf = keyof Messages['sectors']['names']

export function sectorName(etf: string, fallback: string) {
  const key = `sectors.names.${etf}` as `sectors.names.${SectorEtf}`
  return i18n.global.te(key) ? i18n.global.t(key) : fallback
}
