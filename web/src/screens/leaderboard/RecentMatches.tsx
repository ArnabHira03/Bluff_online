import type { MatchRecord, MatchRecordPlayer } from '../../protocol'
import { endedAtLabel, matchPlayerLabel, playerCountLabel } from '../leaderboardFormat'
import { LeaverCard, PlaceCard, UnplacedCard } from './cards'
import { Panel } from './Panel'

function MatchPlayer({ player }: { player: MatchRecordPlayer }) {
  const label = matchPlayerLabel(player)
  const placed = player.result === 'placed' && player.placement !== null
  return (
    <li
      data-testid="match-player"
      data-nickname={player.nickname}
      data-result={player.result}
      className="flex min-w-0 items-center gap-2 py-1"
    >
      {placed ? <PlaceCard label={label} first={player.placement === 1} /> : player.result === 'leaver' ? <LeaverCard /> : <UnplacedCard />}
      <span className="flex min-w-0 flex-col gap-0.5">
        <span className={`truncate text-[15px] leading-5 font-semibold ${placed ? 'text-ink' : 'text-mute'}`}>{player.nickname}</span>
        {!placed && <span className="text-[12px] leading-none font-medium text-mute">{label}</span>}
      </span>
    </li>
  )
}

function CountLabel({ count }: { count: number }) {
  const [number, ...words] = playerCountLabel(count).split(' ')
  return (
    <span className="flex shrink-0 items-baseline gap-1 text-[13px] font-medium text-mute">
      <span className="index text-[18px] leading-none text-ink">{number}</span> {words.join(' ')}
    </span>
  )
}

export function RecentMatches({ matches }: { matches: MatchRecord[] }) {
  return (
    <Panel title="Recent matches" id="recent-matches-title">
      <ol className="flex flex-col">
        {matches.map((match, index) => (
          <li
            key={match.id}
            data-testid="match-row"
            data-match-id={match.id}
            className="flex animate-drop flex-col gap-2 border-b border-edge py-3 last:border-b-0"
            style={{ animationDelay: `${Math.min(index, 8) * 60}ms` }}
          >
            <div className="flex items-baseline justify-between gap-3">
              <time dateTime={match.ended_at} className="min-w-0 truncate text-[14px] font-semibold">
                {endedAtLabel(match.ended_at)}
              </time>
              <CountLabel count={match.player_count} />
            </div>
            <ol className="grid grid-cols-2 gap-x-3 min-[480px]:grid-cols-3">
              {match.players.map((player) => (
                <MatchPlayer key={player.nickname} player={player} />
              ))}
            </ol>
          </li>
        ))}
      </ol>
    </Panel>
  )
}
