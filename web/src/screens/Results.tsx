import type { ClientAction, Snapshot } from '../protocol'
import { primaryButton, secondaryButton } from '../game/Sheet'
import { DEAL_STEP, Podium } from './results/Podium'
import { SetAside } from './results/SetAside'
import { dealHand, playersWord } from './results/hand'

type ResultsProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
}

export function Results({ snapshot, send }: ResultsProps) {
  const isHost = snapshot.host === snapshot.you
  const ranking = snapshot.match?.ranking ?? []
  const { podium, rest } = dealHand(ranking)

  return (
    <main data-testid="screen-results" className="bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col font-sans text-ink">
      <div className="flex h-14 items-baseline justify-between gap-2 px-3 pt-4">
        <h1 className="text-[26px] leading-none font-bold">Results</h1>
        <p className="flex items-baseline gap-1.5 text-[14px] font-medium text-mute">
          <span className="index text-[22px] leading-none text-ink">{ranking.length}</span>
          {playersWord(ranking.length)}
        </p>
      </div>
      <div className="flex flex-1 flex-col gap-4 px-3 pt-3 pb-3">
        {podium.length > 0 && <Podium standings={podium} you={snapshot.you} />}
        {rest.length > 0 && <SetAside standings={rest} you={snapshot.you} delay={podium.length * DEAL_STEP + 80} />}
      </div>
      <div className="sticky bottom-0 z-10 px-3 pt-1 pb-[max(12px,env(safe-area-inset-bottom))]">
        <div className="flex flex-col gap-3 rounded-2xl bg-stock p-3 shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]">
          {isHost ? (
            <button type="button" data-testid="btn-rematch" className={primaryButton} onClick={() => send({ type: 'rematch' })}>
              Rematch
            </button>
          ) : (
            <p className="text-center text-[15px] text-mute text-pretty">Waiting for the host to start a rematch.</p>
          )}
          <button type="button" data-testid="btn-leave-room" className={secondaryButton} onClick={() => send({ type: 'leave' })}>
            Leave
          </button>
        </div>
      </div>
    </main>
  )
}
