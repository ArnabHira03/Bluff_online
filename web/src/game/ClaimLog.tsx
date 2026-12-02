import type { MatchView } from '../protocol'
import { claimLine } from './logic'

type Props = {
  match: MatchView
  onClose: () => void
}

export function ClaimLog({ match, onClose }: Props) {
  return (
    <aside
      data-testid="claim-log"
      className="fixed top-12 right-0 bottom-0 z-20 flex w-64 max-w-[75vw] flex-col border-l border-gray-400 bg-white"
    >
      <div className="flex items-center justify-between border-b border-gray-300 px-2 py-1">
        <span className="font-semibold">Claims this round</span>
        <button type="button" className="px-2 py-1 underline" onClick={onClose}>
          Close
        </button>
      </div>
      <ol className="flex-1 overflow-y-auto px-2 py-1 text-sm">
        {match.claim_log.length === 0 && <li className="text-gray-600">No claims yet</li>}
        {match.claim_log.map((entry, i) => (
          <li key={i} className={entry.call ? 'font-bold' : ''}>
            {claimLine(entry, match.seats, match.round_rank)}
          </li>
        ))}
      </ol>
    </aside>
  )
}
