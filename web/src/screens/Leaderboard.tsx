import { useEffect, useState } from 'react'
import { ApiError, getLeaderboard } from '../api'
import { Button } from '../components/Button'

type LoadState = { kind: 'loading' } | { kind: 'error'; message: string } | { kind: 'ready'; entries: unknown[] }

function entryText(entry: unknown): string {
  if (typeof entry === 'object' && entry !== null && typeof (entry as { nickname?: unknown }).nickname === 'string') {
    return (entry as { nickname: string }).nickname
  }
  return JSON.stringify(entry)
}

export function Leaderboard({ onBack }: { onBack: () => void }) {
  const [state, setState] = useState<LoadState>({ kind: 'loading' })

  useEffect(() => {
    let active = true
    getLeaderboard()
      .then((entries) => {
        if (active) setState({ kind: 'ready', entries: Array.isArray(entries) ? entries : [] })
      })
      .catch((caught: unknown) => {
        if (active) setState({ kind: 'error', message: caught instanceof ApiError ? caught.message : 'something went wrong' })
      })
    return () => {
      active = false
    }
  }, [])

  return (
    <main data-testid="screen-leaderboard" className="mx-auto flex max-w-md flex-col gap-4 p-4">
      <h1 className="text-2xl font-bold">Leaderboard</h1>
      {state.kind === 'loading' && <p>Loading…</p>}
      {state.kind === 'error' && <p className="text-red-700">{state.message}</p>}
      {state.kind === 'ready' && state.entries.length === 0 && <p>No matches played yet</p>}
      {state.kind === 'ready' && state.entries.length > 0 && (
        <ol className="flex flex-col gap-2">
          {state.entries.map((entry, index) => (
            <li key={index} className="rounded border px-3 py-2">
              {entryText(entry)}
            </li>
          ))}
        </ol>
      )}
      <Button onClick={onBack}>Back</Button>
    </main>
  )
}
