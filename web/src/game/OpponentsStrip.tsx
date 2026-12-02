import type { MatchView, PlayerId } from '../protocol'
import { Countdown } from './Countdown'
import { cardCountText, orderOpponents, placeLabel } from './logic'

type Props = {
  match: MatchView
  you: PlayerId
  countdownFor: PlayerId | null
  turnSeconds: number
}

export function OpponentsStrip({ match, you, countdownFor, turnSeconds }: Props) {
  const opponents = orderOpponents(match.seats, you)
  return (
    <div className="flex gap-2 overflow-x-auto px-2 py-2">
      {opponents.map((seat) => {
        const isTurn = match.turn === seat.player_id
        const canChallenge = match.challenge_right === seat.player_id
        const left = seat.status === 'leaver'
        return (
          <div
            key={seat.player_id}
            data-testid="opponent-chip"
            data-player-id={seat.player_id}
            data-turn={isTurn ? 'true' : 'false'}
            className={`flex min-w-20 shrink-0 flex-col items-center rounded border border-gray-400 px-2 py-1 text-xs ${
              isTurn ? 'ring-2 ring-blue-600' : ''
            } ${left ? 'opacity-40' : ''}`}
          >
            <span className="max-w-24 truncate font-semibold">{seat.nickname}</span>
            <span>{cardCountText(seat.card_count)}</span>
            {isTurn && <span className="text-blue-700">turn</span>}
            {countdownFor === seat.player_id && (
              <Countdown seconds={turnSeconds} testId="turn-countdown" warn playerId={seat.player_id} />
            )}
            {canChallenge && <span className="text-red-700">can challenge</span>}
            {!seat.connected && !left && <span className="text-gray-600">offline</span>}
            {seat.status === 'finished' && <span>🏁 {seat.place === null ? '' : placeLabel(seat.place)}</span>}
            {seat.status === 'pending' && <span className="animate-pulse font-bold text-orange-600">Last cards!</span>}
            {left && <span>left</span>}
          </div>
        )
      })}
    </div>
  )
}
