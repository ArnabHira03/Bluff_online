import type { MatchView } from '../protocol'
import { roundRankBadge } from './logic'

type Props = {
  match: MatchView
  turnLine: string
}

export function Pile({ match, turnLine }: Props) {
  return (
    <div className="flex flex-col items-center gap-1 py-3">
      <div data-testid="round-rank" className="rounded border-2 border-gray-800 px-4 py-2 text-2xl font-bold">
        {roundRankBadge(match.round_rank)}
      </div>
      <div data-testid="pile-count" className="text-lg">
        Pile: {match.pile_count}
      </div>
      <div className="text-sm">{turnLine}</div>
    </div>
  )
}
