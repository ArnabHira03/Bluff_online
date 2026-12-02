import { useState, type FormEvent } from 'react'
import { ApiError, createRoom, joinRoom } from '../api'
import type { JoinResponse } from '../protocol'
import { Button } from '../components/Button'
import { normalizeCode } from '../session'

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
    <main data-testid="screen-home" className="mx-auto flex max-w-md flex-col gap-4 p-4">
      <h1 className="text-2xl font-bold">Bluff</h1>
      {notice && <p className="rounded bg-gray-200 p-2">{notice}</p>}
      <label className="flex flex-col gap-1">
        <span>Nickname</span>
        <input
          data-testid="input-nickname"
          className="rounded border px-3 py-2"
          value={nickname}
          maxLength={20}
          autoComplete="nickname"
          onChange={(event) => setNickname(event.target.value)}
        />
      </label>
      <Button data-testid="btn-create" disabled={busy} onClick={() => void onCreate()}>
        Create room
      </Button>
      <form className="flex flex-col gap-2" onSubmit={onJoin}>
        <label className="flex flex-col gap-1">
          <span>Room code</span>
          <input
            data-testid="input-code"
            className="rounded border px-3 py-2 uppercase"
            value={code}
            maxLength={4}
            autoCapitalize="characters"
            autoComplete="off"
            onChange={(event) => setCode(event.target.value.toUpperCase())}
          />
        </label>
        <Button data-testid="btn-join" type="submit" disabled={busy}>
          Join
        </Button>
      </form>
      {error && (
        <p role="alert" className="text-red-700">
          {error}
        </p>
      )}
      <Button onClick={onLeaderboard}>Leaderboard</Button>
    </main>
  )
}
