import type { PlayerId, Standing } from '../../protocol'
import { ordinal, resultLabel } from '../format'

export const DEAL_STEP = 140

type Props = {
  standings: Standing[]
  you: PlayerId
}

export function Podium({ standings, you }: Props) {
  return (
    <div className="flex flex-col">
      <ol aria-label="Podium" className="flex items-end justify-center gap-2.5 px-1 pt-2 pb-3">
        {standings.map((standing, position) => (
          <PodiumCard
            key={standing.player_id}
            standing={standing}
            isYou={standing.player_id === you}
            delay={position * DEAL_STEP}
            width={widthFor(standings.length, position)}
            tilt={TILTS[position] ?? ''}
            roomy={standings.length < 3}
          />
        ))}
      </ol>
      <span aria-hidden="true" className="h-0.5 rounded-full bg-navy" />
    </div>
  )
}

const TILTS = ['-rotate-[1.5deg]', 'rotate-[1deg]', 'rotate-[2.5deg]']

const WIDTHS: Record<number, string[]> = {
  1: ['w-[min(42%,176px)]'],
  2: ['w-[min(calc((100%-10px)*0.42),176px)]', 'w-[min(calc((100%-10px)*0.36),152px)]'],
  3: ['w-[min(calc((100%-20px)*0.37),180px)]', 'w-[min(calc((100%-20px)*0.315),150px)]', 'w-[min(calc((100%-20px)*0.315),150px)]'],
}

function widthFor(count: number, position: number): string {
  return (WIDTHS[Math.min(count, 3)] ?? WIDTHS[3])[Math.min(position, 2)]
}

type CardProps = {
  standing: Standing
  isYou: boolean
  delay: number
  width: string
  tilt: string
  roomy: boolean
}

function PodiumCard({ standing, isYou, delay, width, tilt, roomy }: CardProps) {
  const place = standing.place ?? 0
  const label = ordinal(place)
  const digits = String(place)
  const suffix = label.slice(digits.length)
  const first = place === 1
  const tone = first ? 'text-pip' : 'text-ink'
  const lift = first ? 'shadow-lift -translate-y-1.5' : 'shadow-card'
  const corner = first ? (roomy ? 'text-[34px]' : 'text-[30px]') : roomy ? 'text-[28px]' : 'text-[24px]'
  const name = roomy ? 'text-[17px]' : 'text-[clamp(13px,3.7vw,15px)]'

  return (
    <li
      data-testid="ranking-row"
      data-player-id={standing.player_id}
      data-result={standing.result}
      data-place={digits}
      className={`${width} shrink-0 animate-drop`}
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className={`relative flex aspect-[5/7] flex-col rounded-[9px] bg-face ${lift} ${tilt}`}>
        <span className={`index absolute top-2 left-2.5 leading-none ${corner} ${tone}`}>
          {digits}
          <span className="text-[14px]">{suffix}</span>
        </span>
        <span aria-hidden="true" className={`index absolute right-2.5 bottom-2 rotate-180 leading-none ${corner} ${tone}`}>
          {digits}
          <span className="text-[14px]">{suffix}</span>
        </span>
        <div className="flex flex-1 flex-col items-center justify-center gap-0.5 pt-3 text-center">
          <span className={`line-clamp-2 w-full px-2 leading-[1.2] font-semibold hyphens-auto [overflow-wrap:anywhere] ${name}`}>
            {standing.nickname}
          </span>
          {isYou && <span className="text-[13px] leading-4 text-mute">(you)</span>}
        </div>
        <span className="sr-only">{resultLabel(standing)}</span>
      </div>
    </li>
  )
}
