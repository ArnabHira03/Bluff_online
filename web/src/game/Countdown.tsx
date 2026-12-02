import { countdownText, isUrgent } from './logic'

type Props = {
  seconds: number
  testId: string
  playerId?: string
  warn?: boolean
}

export function Countdown({ seconds, testId, playerId, warn = false }: Props) {
  return (
    <span
      data-testid={testId}
      data-player-id={playerId}
      className={`font-mono font-bold tabular-nums ${warn && isUrgent(seconds) ? 'text-red-600' : ''}`}
    >
      {countdownText(seconds)}
    </span>
  )
}
