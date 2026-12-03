import { useId, useState, type FormEvent } from 'react'
import { ApiError, createRoom, joinRoom } from '../api'
import type { JoinResponse } from '../protocol'
import { normalizeCode } from '../session'
import { CardBack } from '../game/CardFace'
import { primaryButton, secondaryButton } from '../game/Sheet'
import { CodeSlots } from './home/CodeSlots'

type HomeProps = {
  initialNickname: string
  initialCode: string
  notice: string | null
  onEntered: (response: JoinResponse, nickname: string) => void
  onLeaderboard: () => void
}

export function Home({ initialNickname, initialCode, notice, onEntered, onLeaderboard }: HomeProps) {
  const [nickname, setNickname] = useState(initialNickname)
  const [code, setCode] = useState(initialCode)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const nicknameId = useId()

  const run = async (action: () => Promise<JoinResponse>) => {
    setBusy(true)
    setError(null)
    try {
      const response = await action()
      onEntered(response, nickname.trim())
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'something went wrong')
      setBusy(false)
    }
  }

  const onCreate = () => run(() => createRoom(nickname))

  const onJoin = (event: FormEvent) => {
    event.preventDefault()
    const target = normalizeCode(code)
    if (target === '') {
      setError('enter a room code')
      return
    }
    void run(() => joinRoom(target, nickname))
  }

  return (
    <main
      data-testid="screen-home"
      className="bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col px-3 pt-6 pb-[max(12px,env(safe-area-inset-bottom))] font-sans text-ink"
    >
      <div className="my-auto flex flex-col">
        <header className="flex items-end justify-between px-1 pb-6">
          <h1 className="index text-[64px] leading-[0.85]">Bluff</h1>
          <span className="relative mr-3 mb-1 h-[58px] w-[64px]" aria-hidden="true">
            <CardBack className="absolute top-1 left-0 h-[52px] w-[38px] origin-bottom -rotate-12 p-1" />
            <CardBack className="absolute top-0 left-[22px] h-[52px] w-[38px] origin-bottom rotate-6 p-1" />
          </span>
        </header>

        {notice && <p className="mb-3 rounded-lg bg-stock px-3.5 py-3 text-[15px] font-medium text-pretty shadow-card">{notice}</p>}

        <form
          className="flex flex-col gap-5 rounded-2xl bg-stock p-4 pt-5 shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]"
          onSubmit={onJoin}
        >
          <div className="flex flex-col gap-2">
            <label htmlFor={nicknameId} className="text-[15px] font-semibold">
              Nickname
            </label>
            <input
              id={nicknameId}
              data-testid="input-nickname"
              className="h-12 w-full rounded-[10px] border-[1.5px] border-ink/30 bg-stock px-3.5 text-[17px] font-medium caret-navy transition-colors placeholder:text-mute focus:border-navy"
              value={nickname}
              maxLength={20}
              placeholder="Your name"
              autoComplete="nickname"
              onChange={(event) => setNickname(event.target.value)}
            />
          </div>
          <CodeSlots value={code} onChange={setCode} />
          <button data-testid="btn-join" type="submit" className={primaryButton} disabled={busy}>
            Join
          </button>
          {error && (
            <p role="alert" className="-mt-1 text-center text-[15px] font-semibold text-pip-deep">
              {error}
            </p>
          )}
        </form>

        <div className="flex items-center gap-3 px-1 py-4 text-[14px] font-medium text-mute" aria-hidden="true">
          <span className="h-px flex-1 bg-edge" />
          or
          <span className="h-px flex-1 bg-edge" />
        </div>

        <button
          data-testid="btn-create"
          type="button"
          className={`${secondaryButton} disabled:text-faint disabled:shadow-[0_0_0_1.5px_var(--color-faint)]`}
          disabled={busy}
          onClick={() => void onCreate()}
        >
          Create room
        </button>
      </div>

      <div className="flex justify-center pt-6">
        <button
          type="button"
          className="min-h-11 px-4 text-[15px] font-semibold text-navy underline decoration-navy/40 underline-offset-4 active:text-navy-deep"
          onClick={onLeaderboard}
        >
          Leaderboard
        </button>
      </div>
    </main>
  )
}
