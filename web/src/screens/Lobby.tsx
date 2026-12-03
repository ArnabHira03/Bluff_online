import type { ClientAction, Snapshot } from '../protocol'
import { primaryButton } from '../game/Sheet'
import { shareLink } from '../session'
import { canStart, timerLabel } from './format'
import { ScorePad } from './lobby/ScorePad'
import { ShareStrip } from './lobby/ShareStrip'
import { TimerChips } from './lobby/TimerChips'

type LobbyProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
}

export function Lobby({ snapshot, send }: LobbyProps) {
  const isHost = snapshot.host === snapshot.you
  const link = shareLink(window.location.origin, snapshot.code)
  const count = snapshot.members.length
  const ready = canStart(count)

  return (
    <main data-testid="screen-lobby" className="bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col font-sans text-ink">
      <div className="flex h-14 items-center gap-2 px-3">
        <button
          type="button"
          data-testid="btn-leave-room"
          className="-ml-1 flex min-h-11 shrink-0 items-center gap-0.5 rounded-lg pr-2 pl-1 text-[15px] font-medium text-mute active:text-ink"
          onClick={() => send({ type: 'leave' })}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true" className="size-4">
            <path d="M10 3.5L5.5 8l4.5 4.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" fill="none" />
          </svg>
          Leave
        </button>
        <span className="ml-auto flex items-baseline gap-2">
          <span className="text-[13px] font-medium text-mute">Room code</span>
          <span data-testid="room-code" className="index text-[30px] leading-none tracking-[0.06em]">
            {snapshot.code}
          </span>
        </span>
      </div>
      <div className="flex flex-1 flex-col gap-3 px-3 pt-1 pb-2">
        <ShareStrip link={link} />
        <ScorePad
          members={snapshot.members}
          you={snapshot.you}
          host={snapshot.host}
          canKick={isHost}
          onKick={(playerId) => send({ type: 'kick', player_id: playerId })}
        />
      </div>
      <div className="sticky bottom-0 z-10 px-3 pt-1 pb-[max(12px,env(safe-area-inset-bottom))]">
        <div className="flex flex-col gap-3 rounded-2xl bg-stock p-3 shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]">
          {isHost ? (
            <>
              <div className="flex flex-col gap-2">
                <span className="text-[15px] font-semibold">Turn timer</span>
                <TimerChips value={snapshot.settings.turn_timer} onChange={(turn_timer) => send({ type: 'settings', turn_timer })} />
              </div>
              <div className="flex flex-col gap-1.5">
                <button
                  type="button"
                  data-testid="btn-start"
                  disabled={!ready}
                  aria-describedby={ready ? undefined : 'lobby-start-hint'}
                  className={primaryButton}
                  onClick={() => send({ type: 'start' })}
                >
                  Start
                </button>
                {!ready && (
                  <p id="lobby-start-hint" className="text-center text-[14px] leading-5 text-mute">
                    Needs 3–12 players.
                  </p>
                )}
              </div>
            </>
          ) : (
            <>
              <div className="flex items-baseline justify-between gap-2">
                <span className="text-[15px] font-semibold">Turn timer</span>
                <span className="index text-[22px] leading-none">{timerLabel(snapshot.settings.turn_timer)}</span>
              </div>
              <p className="text-[15px] text-mute text-pretty">Waiting for the host to start. Needs 3–12 players.</p>
            </>
          )}
        </div>
      </div>
    </main>
  )
}
