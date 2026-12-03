import { useState } from 'react'
import type { Member, PlayerId } from '../../protocol'
import { MAX_PLAYERS, MIN_PLAYERS } from '../format'
import { padLines } from './pad'

type Props = {
  members: Member[]
  you: PlayerId
  host: PlayerId | null
  canKick: boolean
  onKick: (playerId: PlayerId) => void
}

export function ScorePad({ members, you, host, canKick, onKick }: Props) {
  const [present] = useState(() => new Set(members.map((member) => member.player_id)))
  const lines = padLines(members, MAX_PLAYERS)
  const dimAt = (number: number) => lines[number - 1]?.member?.connected === false
  const note = <MinimumNote above={dimAt(MIN_PLAYERS)} below={dimAt(MIN_PLAYERS + 1)} />

  return (
    <section aria-labelledby="lobby-title" className="rounded-2xl bg-stock px-3 pt-2.5 pb-1 shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]">
      <div className="flex items-baseline justify-between gap-2 border-b-2 border-ink pb-1.5">
        <h1 id="lobby-title" className="text-[22px] leading-none font-bold">
          Lobby
        </h1>
        <span className="index text-[22px] leading-none" aria-label={`${members.length} of ${MAX_PLAYERS} players`}>
          {members.length}
          <span className="text-faint">/{MAX_PLAYERS}</span>
        </span>
      </div>
      <div className="relative">
        <ol className="flex flex-col">
          {lines.map(({ number, member }) => {
            const minimum = number === MIN_PLAYERS
            const rule = minimum ? 'border-b-2 border-navy' : number === lines.length ? '' : 'border-b border-edge'
            if (member === null) {
              return (
                <li key={`blank-${number}`} className={`relative flex h-11 items-center gap-3 ${rule}`} aria-hidden="true">
                  <span className="index w-6 shrink-0 text-right text-[17px] text-faint">{number}</span>
                  {minimum && note}
                </li>
              )
            }
            const isYou = member.player_id === you
            const isHost = member.player_id === host
            const offline = !member.connected
            return (
              <li
                key={member.player_id}
                data-testid="member"
                data-player-id={member.player_id}
                className={`relative flex h-11 items-center gap-3 ${rule} ${offline ? 'bg-dim' : ''}`}
              >
                <span className={`index w-6 shrink-0 text-right text-[17px] ${offline ? 'text-mute' : 'text-ink'}`}>{number}</span>
                <span className={`flex min-w-0 flex-1 items-center gap-2 py-1.5 ${present.has(member.player_id) ? '' : 'animate-drop'}`}>
                  <span className={`min-w-0 truncate text-[16px] font-semibold ${offline ? 'text-mute' : ''}`}>{member.nickname}</span>
                  {isYou && <span className="shrink-0 text-[14px] text-mute">(you)</span>}
                  {isHost && <span className="tab shrink-0 bg-navy">Host</span>}
                  {offline && <span className="shrink-0 text-[13px] text-mute">offline</span>}
                </span>
                {canKick && !isHost && (
                  <button
                    type="button"
                    data-testid="btn-kick"
                    data-player-id={member.player_id}
                    aria-label={`Kick ${member.nickname}`}
                    className="flex h-11 shrink-0 items-center px-3 text-[15px] font-semibold text-mute underline-offset-4 active:translate-y-px active:text-ink active:underline"
                    onClick={() => onKick(member.player_id)}
                  >
                    Kick
                  </button>
                )}
                {minimum && note}
              </li>
            )
          })}
        </ol>
        <span aria-hidden="true" className="pointer-events-none absolute inset-y-0 left-[30px] w-px bg-navy/40" />
      </div>
    </section>
  )
}

function MinimumNote({ above, below }: { above: boolean; below: boolean }) {
  const top = above ? 'var(--color-dim)' : 'var(--color-stock)'
  const bottom = below ? 'var(--color-dim)' : 'var(--color-stock)'
  return (
    <span
      className="absolute -bottom-2 left-9 z-10 px-1.5 text-[12px] leading-4 font-semibold text-navy"
      style={{ background: `linear-gradient(${top} 0 50%, ${bottom} 50% 100%)` }}
    >
      {MIN_PLAYERS} to start
    </span>
  )
}
