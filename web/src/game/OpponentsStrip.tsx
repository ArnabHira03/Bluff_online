import type { MatchView, PlayerId } from '../protocol'
import { Countdown } from './Countdown'
import { orderOpponents, placeLabel } from './logic'

type Props = {
  match: MatchView
  you: PlayerId
  countdownFor: PlayerId | null
  turnSeconds: number
}

function FlagIcon() {
  return (
    <svg viewBox="0 0 16 16" aria-hidden="true" className="size-3.5 shrink-0">
      <path d="M3.5 14.5V2" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" fill="none" />
      <path d="M4 2.5h8.5l-2 3 2 3H4z" fill="currentColor" />
    </svg>
  )
}

export function OpponentsStrip({ match, you, countdownFor, turnSeconds }: Props) {
  const opponents = orderOpponents(match.seats, you)
  const dense = opponents.length > 6
  const columns = dense ? 'grid-cols-4' : 'grid-cols-3'
  return (
    <div className={`grid ${columns} gap-x-2 ${dense ? 'gap-y-3' : 'gap-y-4'} px-3 pt-4 pb-1`}>
      {opponents.map((seat) => {
        const isTurn = match.turn === seat.player_id
        const canChallenge = match.challenge_right === seat.player_id
        const left = seat.status === 'leaver'
        const finished = seat.status === 'finished'
        const pending = seat.status === 'pending'
        const offline = !seat.connected && !left
        const muted = left || offline || finished
        let note: string = dense ? '' : seat.card_count === 1 ? 'card' : 'cards'
        if (canChallenge) note = 'can challenge'
        if (offline) note = 'offline'
        if (pending) note = 'Last cards!'
        if (left) note = 'left'
        const ground = canChallenge
          ? 'bg-navy text-stock shadow-[0_0_0_1px_var(--color-navy-deep),0_2px_4px_#16161a33]'
          : muted
            ? 'bg-dim shadow-[0_0_0_1px_#16161a1a]'
            : 'bg-stock shadow-card'
        const ring = isTurn ? 'outline-2 outline-offset-0 outline-pip' : ''
        const noteTone = canChallenge
          ? 'font-semibold text-stock'
          : pending
            ? 'font-bold text-pip'
            : 'text-mute'
        return (
          <div
            key={seat.player_id}
            data-testid="opponent-chip"
            data-player-id={seat.player_id}
            data-turn={isTurn ? 'true' : 'false'}
            className={`relative flex ${dense ? 'min-h-12 px-2 pt-1.5 pb-1' : 'min-h-[60px] px-2.5 pt-2 pb-1.5'} min-w-0 flex-col gap-0.5 rounded-lg ${ground} ${ring}`}
          >
            {isTurn && (
              <span className="tab absolute -top-2.5 left-1.5 bg-pip">
                Turn
                {countdownFor === seat.player_id && (
                  <span className="rounded-[3px] bg-face px-1 text-[13px] leading-4 tracking-normal text-ink normal-case">
                    <Countdown seconds={turnSeconds} testId="turn-countdown" warn playerId={seat.player_id} />
                  </span>
                )}
              </span>
            )}
            <span className={`truncate font-semibold ${dense ? 'text-[14px]' : 'text-[15px]'} ${muted && !canChallenge ? 'text-mute' : ''}`}>{seat.nickname}</span>
            <div className={`flex items-baseline gap-x-1.5 flex-wrap`}>
              <span
                className={`index shrink-0 leading-none ${dense ? 'text-[22px]' : 'text-[26px]'} ${pending ? 'text-pip' : muted && !canChallenge ? 'text-mute' : ''}`}
              >
                {seat.card_count}
              </span>
              {finished ? (
                <span className="flex items-center gap-1 text-[12px] font-semibold text-navy">
                  <FlagIcon />
                  {seat.place === null ? '' : placeLabel(seat.place)}
                </span>
              ) : (
                note !== '' && (
                  <span className={`min-w-0 leading-tight ${dense ? 'text-[11px] tracking-[-0.01em]' : 'text-[12px]'} ${noteTone}`}>{note}</span>
                )
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
