import type { ClientAction, Snapshot } from '../protocol'
import { Button } from '../components/Button'
import { placeLabel, resultLabel } from './format'

type ResultsProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
}

export function Results({ snapshot, send }: ResultsProps) {
  const isHost = snapshot.host === snapshot.you
  const ranking = snapshot.match?.ranking ?? []

  return (
    <main data-testid="screen-results" className="mx-auto flex max-w-md flex-col gap-4 p-4">
      <h1 className="text-2xl font-bold">Results</h1>
      <ol className="flex flex-col gap-2">
        {ranking.map((standing) => (
          <li
            key={standing.player_id}
            data-testid="ranking-row"
            data-player-id={standing.player_id}
            className="flex items-center justify-between gap-2 rounded border px-3 py-2"
          >
            <span className="w-10 font-bold">{placeLabel(standing)}</span>
            <span className="flex-1">
              {standing.nickname}
              {standing.player_id === snapshot.you && ' (you)'}
            </span>
            <span className="text-gray-600">{resultLabel(standing)}</span>
          </li>
        ))}
      </ol>
      {isHost ? (
        <Button data-testid="btn-rematch" onClick={() => send({ type: 'rematch' })}>
          Rematch
        </Button>
      ) : (
        <p>Waiting for the host to start a rematch.</p>
      )}
      <Button data-testid="btn-leave-room" onClick={() => send({ type: 'leave' })}>
        Leave
      </Button>
    </main>
  )
}
