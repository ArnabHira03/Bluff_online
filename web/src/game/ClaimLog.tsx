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
      className="bluff-table fixed top-14 right-0 bottom-0 z-[36] flex w-72 max-w-[80vw] flex-col rounded-tl-2xl bg-stock font-sans text-ink shadow-[0_0_0_1px_var(--color-edge),-12px_0_32px_#16161a40]"
    >
      <div className="flex items-center justify-between border-b-2 border-navy px-4 py-2">
        <span className="text-[16px] font-semibold">Claims this round</span>
        <button type="button" className="min-h-11 px-2 text-[15px] font-semibold text-navy underline underline-offset-4" onClick={onClose}>
          Close
        </button>
      </div>
      <ol className="flex-1 overflow-y-auto px-4 py-2 text-[15px]">
        {match.claim_log.length === 0 && <li className="py-2 text-mute">No claims yet</li>}
        {match.claim_log.map((entry, i) => (
          <li
            key={i}
            className={`border-b border-edge py-2.5 tabular-nums last:border-b-0 ${entry.call ? 'font-bold' : entry.kind === 'pass' ? 'text-mute' : ''}`}
          >
            {claimLine(entry, match.seats, match.round_rank)}
          </li>
        ))}
      </ol>
    </aside>
  )
}
