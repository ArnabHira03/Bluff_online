import type { PlayerId, Standing } from '../../protocol'
import { CardBack } from '../../game/CardFace'
import { placeLabel, resultLabel } from '../format'

type Props = {
  standings: Standing[]
  you: PlayerId
  delay: number
}

const ROW_STEP = 60

export function SetAside({ standings, you, delay }: Props) {
  return (
    <div
      className="relative animate-drop rounded-2xl bg-stock px-3 shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]"
      style={{ animationDelay: `${delay}ms` }}
    >
      <ol aria-label="Unplaced and leavers" className="flex flex-col">
        {standings.map((standing, position) => {
          const leaver = standing.result === 'leaver'
          return (
            <li
              key={standing.player_id}
              data-testid="ranking-row"
              data-player-id={standing.player_id}
              data-result={standing.result}
              data-place={standing.place === null ? '' : String(standing.place)}
              className={`-mx-3 flex h-11 animate-drop items-center gap-3 border-b border-edge px-3 first:rounded-t-2xl last:rounded-b-2xl last:border-b-0 ${leaver ? 'bg-dim' : ''}`}
              style={{ animationDelay: `${delay + 60 + position * ROW_STEP}ms` }}
            >
              <span className="flex w-6 shrink-0 justify-end">
                <span className="sr-only">{placeLabel(standing)}</span>
                {leaver ? (
                  <CardBack className="h-[30px] w-[22px] -rotate-6 rounded-[5px]! p-[3px]!" />
                ) : (
                  <span aria-hidden="true" className="block h-[30px] w-[22px] rounded-[5px] border-[1.5px] border-dashed border-navy/35" />
                )}
              </span>
              <span className="flex min-w-0 flex-1 items-baseline gap-2">
                <span className="min-w-0 truncate text-[16px] font-semibold text-mute">{standing.nickname}</span>
                {standing.player_id === you && <span className="shrink-0 text-[14px] text-mute">(you)</span>}
              </span>
              <span className="shrink-0 text-[13px] font-medium text-mute">{resultLabel(standing)}</span>
            </li>
          )
        })}
      </ol>
    </div>
  )
}
