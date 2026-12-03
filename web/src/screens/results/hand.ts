import type { Standing } from '../../protocol'

export type Hand = {
  podium: Standing[]
  rest: Standing[]
}

export function dealHand(ranking: Standing[]): Hand {
  const podium = ranking.filter((standing) => standing.result === 'placed')
  const rest = ranking.filter((standing) => standing.result !== 'placed')
  return { podium, rest }
}

export function playersWord(count: number): string {
  return count === 1 ? 'player' : 'players'
}
