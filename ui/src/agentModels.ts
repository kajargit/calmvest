import { t } from './i18n'
import type { StrategyTarget } from './types'

type ModelId = 'conservative' | 'balanced' | 'growth' | 'equity'

export interface ModelPortfolio {
  id: ModelId
  readonly label: string
  readonly description: string
  targets: StrategyTarget[]
}

function model(id: ModelId, targets: StrategyTarget[]): ModelPortfolio {
  return {
    id,
    get label() { return t(`agentModels.${id}.label`) },
    get description() { return t(`agentModels.${id}.description`) },
    targets,
  }
}

export const MODEL_PORTFOLIOS: ModelPortfolio[] = [
  model('conservative', [{ symbol: 'VWCE.DE', target_pct: 40 }, { symbol: 'VAGF.DE', target_pct: 60 }]),
  model('balanced', [{ symbol: 'VWCE.DE', target_pct: 60 }, { symbol: 'VAGF.DE', target_pct: 40 }]),
  model('growth', [{ symbol: 'VWCE.DE', target_pct: 90 }, { symbol: 'VAGF.DE', target_pct: 10 }]),
  model('equity', [{ symbol: 'VWCE.DE', target_pct: 100 }]),
]

export function tickerName(symbol: string): string | undefined {
  if (symbol === 'VWCE.DE') return t('agentModels.tickers.VWCE')
  if (symbol === 'VAGF.DE') return t('agentModels.tickers.VAGF')
  return undefined
}

function key(targets: StrategyTarget[]) {
  return targets.map(t => `${t.symbol}:${t.target_pct}`).sort().join('|')
}

export function matchingModel(targets: StrategyTarget[]): ModelPortfolio | null {
  const wanted = key(targets)
  return MODEL_PORTFOLIOS.find(m => key(m.targets) === wanted) ?? null
}
