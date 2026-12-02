import type { LeaderboardEntry, MatchRecord } from '../protocol'
import { Button } from '../components/Button'
import { averageFinishLabel, endedAtLabel, matchPlayerLabel, playerCountLabel } from './leaderboardFormat'

export type LeaderboardState =
  | { kind: 'loading' }
  | { kind: 'error'; message: string }
  | { kind: 'ready'; entries: LeaderboardEntry[]; matches: MatchRecord[] }

const cell = 'border-b px-2 py-1 whitespace-nowrap'

function Standings({ entries }: { entries: LeaderboardEntry[] }) {
  if (entries.length === 0) return <p data-testid="leaderboard-empty">No matches played yet</p>
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full text-left text-sm">
        <thead>
          <tr>
            <th className={cell}>#</th>
            <th className={cell}>Player</th>
            <th className={cell}>Matches</th>
            <th className={cell}>Wins</th>
            <th className={cell}>Avg finish</th>
            <th className={cell}>Successful challenges</th>
            <th className={cell}>Caught bluffing</th>
            <th className={cell}>Bluffs got away</th>
          </tr>
        </thead>
        <tbody>
          {entries.map((entry, index) => (
            <tr key={entry.nickname} data-testid="leaderboard-row" data-nickname={entry.nickname}>
              <td className={cell}>{index + 1}</td>
              <td className={cell}>{entry.nickname}</td>
              <td className={cell}>{entry.matches_played}</td>
              <td className={cell}>{entry.wins}</td>
              <td className={cell}>{averageFinishLabel(entry.average_finish)}</td>
              <td className={cell}>{entry.successful_challenges}</td>
              <td className={cell}>{entry.caught_bluffing}</td>
              <td className={cell}>{entry.bluffs_got_away}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function RecentMatches({ matches }: { matches: MatchRecord[] }) {
  if (matches.length === 0) return null
  return (
    <section className="flex flex-col gap-2">
      <h2 className="text-xl font-bold">Recent matches</h2>
      <ul className="flex flex-col gap-2">
        {matches.map((match) => (
          <li key={match.id} data-testid="match-row" data-match-id={match.id} className="rounded border px-3 py-2">
            <p className="text-sm text-gray-600">
              {endedAtLabel(match.ended_at)} · {playerCountLabel(match.player_count)}
            </p>
            <ol className="flex flex-col">
              {match.players.map((player) => (
                <li
                  key={player.nickname}
                  data-testid="match-player"
                  data-nickname={player.nickname}
                  data-result={player.result}
                  className="flex justify-between gap-2"
                >
                  <span>{player.nickname}</span>
                  <span className="text-gray-600">{matchPlayerLabel(player)}</span>
                </li>
              ))}
            </ol>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function LeaderboardView({ state, onBack }: { state: LeaderboardState; onBack: () => void }) {
  return (
    <main data-testid="screen-leaderboard" className="mx-auto flex max-w-md flex-col gap-4 p-4">
      <h1 className="text-2xl font-bold">Leaderboard</h1>
      {state.kind === 'loading' && <p>Loading…</p>}
      {state.kind === 'error' && <p className="text-red-700">{state.message}</p>}
      {state.kind === 'ready' && (
        <>
          <Standings entries={state.entries} />
          <RecentMatches matches={state.matches} />
        </>
      )}
      <Button onClick={onBack}>Back</Button>
    </main>
  )
}
