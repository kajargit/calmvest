export type FearGreedLevel = 'extreme-fear' | 'fear' | 'neutral' | 'greed' | 'extreme-greed'

export function fearGreedLevel(score: number): FearGreedLevel {
  if (score <= 24) return 'extreme-fear'
  if (score <= 44) return 'fear'
  if (score <= 55) return 'neutral'
  if (score <= 74) return 'greed'
  return 'extreme-greed'
}
