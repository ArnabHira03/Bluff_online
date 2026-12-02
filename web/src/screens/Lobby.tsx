import { useState } from 'react'
import type { ClientAction, Snapshot } from '../protocol'
import { Button } from '../components/Button'
import { copyText } from '../components/copy'
import { shareLink } from '../session'
import { TIMER_OPTIONS, canStart, timerLabel, timerToValue, valueToTimer } from './format'

type LobbyProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
}

export function Lobby({ snapshot, send }: LobbyProps) {
  const [copied, setCopied] = useState<string | null>(null)
  const isHost = snapshot.host === snapshot.you
  const link = shareLink(window.location.origin, snapshot.code)
  const count = snapshot.members.length

  const onCopy = async () => {
    const ok = await copyText(link)
    setCopied(ok ? 'Copied' : 'Copy failed')
  }

  return (
    <main data-testid="screen-lobby" className="mx-auto flex max-w-md flex-col gap-4 p-4">
      <h1 className="text-2xl font-bold">Lobby</h1>
      <p>
        Room code{' '}
        <span data-testid="room-code" className="font-mono text-2xl font-bold">
          {snapshot.code}
        </span>
      </p>
      <div className="flex flex-col gap-2">
        <a data-testid="share-link" href={link} className="break-all text-blue-700 underline">
          {link}
        </a>
        <div className="flex items-center gap-2">
          <Button onClick={() => void onCopy()}>Copy link</Button>
          {copied && <span>{copied}</span>}
        </div>
      </div>
      <section className="flex flex-col gap-2">
        <h2 className="font-semibold">Players ({count}/12)</h2>
        <ul className="flex flex-col gap-2">
          {snapshot.members.map((member) => (
            <li
              key={member.player_id}
              data-testid="member"
              data-player-id={member.player_id}
              className="flex items-center justify-between gap-2 rounded border px-3 py-2"
            >
              <span className={member.connected ? '' : 'text-gray-500'}>
                {member.nickname}
                {member.player_id === snapshot.you && ' (you)'}
                {member.player_id === snapshot.host && ' ★ Host'}
                {!member.connected && ' (disconnected)'}
              </span>
              {isHost && member.player_id !== snapshot.host && (
                <Button
                  data-testid="btn-kick"
                  data-player-id={member.player_id}
                  onClick={() => send({ type: 'kick', player_id: member.player_id })}
                >
                  Kick
                </Button>
              )}
            </li>
          ))}
        </ul>
      </section>
      <label className="flex items-center justify-between gap-2">
        <span>Turn timer</span>
        {isHost ? (
          <select
            data-testid="select-timer"
            className="rounded border px-3 py-2"
            value={timerToValue(snapshot.settings.turn_timer)}
            onChange={(event) => send({ type: 'settings', turn_timer: valueToTimer(event.target.value) })}
          >
            {TIMER_OPTIONS.map((option) => (
              <option key={timerToValue(option)} value={timerToValue(option)}>
                {timerLabel(option)}
              </option>
            ))}
          </select>
        ) : (
          <span>{timerLabel(snapshot.settings.turn_timer)}</span>
        )}
      </label>
      {isHost ? (
        <Button data-testid="btn-start" disabled={!canStart(count)} onClick={() => send({ type: 'start' })}>
          Start
        </Button>
      ) : (
        <p>Waiting for the host to start. Needs 3–12 players.</p>
      )}
      <Button data-testid="btn-leave-room" onClick={() => send({ type: 'leave' })}>
        Leave
      </Button>
    </main>
  )
}
