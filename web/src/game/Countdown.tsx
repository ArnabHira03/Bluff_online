import { countdownText, isUrgent } from './logic'

type Props = {
  seconds: number
  testId: string
  playerId?: string
  warn?: boolean
  className?: string
}

export function Countdown({ seconds, testId, playerId, warn = false, className = '' }: Props) {
  return (
    <span
      data-testid={testId}
      data-player-id={playerId}
      className={`index tabular-nums ${className} ${warn && isUrgent(seconds) ? 'text-red-600' : ''}`}
    >
      {countdownText(seconds)}
    </span>
  )
}
