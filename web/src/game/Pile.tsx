import type { MatchView } from '../protocol'
import { CardBack } from './CardFace'
import { claimText, nicknameOf, roundRankBadge } from './logic'

const FAN = ['-rotate-[16deg]', '-rotate-6', 'rotate-[5deg]', 'rotate-[15deg]']

type Props = {
  match: MatchView
  compact: boolean
}

export function Pile({ match, compact }: Props) {
  const backs = Math.min(match.pile_count, FAN.length)
  const latest = match.claim_log.length === 0 ? null : match.claim_log[match.claim_log.length - 1]
  return (
    <div className={`flex flex-col items-center ${compact ? 'gap-0 py-1' : 'gap-2 py-4'}`}>
      <div className={`relative w-full ${compact ? '-my-4 h-[150px] scale-[0.76]' : 'h-[150px]'}`}>
        {backs === 0 && (
          <span
            className="absolute top-2 left-1/2 h-[130px] w-[92px] -translate-x-1/2 rounded-[9px] border-2 border-dashed border-navy/35"
            aria-hidden="true"
          />
        )}
        {FAN.slice(FAN.length - backs).map((turn, i) => (
          <CardBack
            key={i}
            className={`absolute top-2 left-[calc(50%-46px)] h-[130px] w-[92px] origin-[50%_120%] ${backs === 1 ? '' : turn}`}
          />
        ))}
        <div className="absolute top-[46px] left-1/2 flex min-w-[96px] -translate-x-1/2 flex-col items-center rounded-[4px] border-2 border-navy bg-stock px-2 pt-1 pb-1.5 shadow-[0_0_0_3px_var(--color-stock),0_4px_10px_#16161a40]">
          <span data-testid="pile-count" className="index text-[34px] leading-none text-navy" aria-label={`Pile: ${match.pile_count}`}>
            {match.pile_count}
          </span>
          <span
            data-testid="round-rank"
            className={`index mt-1 w-full border-t-[1.5px] border-navy pt-1 text-center leading-none whitespace-nowrap ${
              match.round_rank === null ? 'text-[13px] font-bold tracking-normal text-mute' : 'text-[15px] tracking-[0.12em] text-pip'
            }`}
          >
            {roundRankBadge(match.round_rank)}
          </span>
        </div>
      </div>
      <div className="min-h-7 text-center text-[17px] font-medium">
        {latest !== null && (
          <>
            {nicknameOf(match.seats, latest.player)}:{' '}
            <span className="index text-[21px]">{claimText(latest, match.round_rank)}</span>
          </>
        )}
      </div>
    </div>
  )
}
