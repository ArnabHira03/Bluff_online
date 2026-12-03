import type { LeaderboardEntry } from '../../protocol'
import { averageFinishLabel } from '../leaderboardFormat'
import { RankCard } from './cards'
import { Panel } from './Panel'

const STATS = [
  { key: 'average_finish', label: 'average finish' },
  { key: 'successful_challenges', label: 'successful challenges' },
  { key: 'caught_bluffing', label: 'caught bluffing' },
  { key: 'bluffs_got_away', label: 'bluffs got away' },
] as const

function statValue(entry: LeaderboardEntry, key: (typeof STATS)[number]['key']): string {
  return key === 'average_finish' ? averageFinishLabel(entry.average_finish) : String(entry[key])
}

export function Standings({ entries }: { entries: LeaderboardEntry[] }) {
  return (
    <Panel title="Standings" id="standings-title">
      <ol className="flex flex-col">
        {entries.map((entry, index) => (
          <li
            key={entry.nickname}
            data-testid="leaderboard-row"
            data-nickname={entry.nickname}
            className="flex flex-col gap-2 border-b border-edge py-2.5 last:border-b-0"
          >
            <div className="flex items-start gap-3">
              <span className="animate-drop" style={{ animationDelay: `${Math.min(index, 12) * 45}ms` }}>
                <RankCard rank={index + 1} />
              </span>
              <div className="flex min-w-0 flex-1 flex-col gap-1">
                <span data-stat="nickname" className="truncate text-[17px] leading-6 font-semibold">
                  {entry.nickname}
                </span>
                <span className="flex items-baseline gap-1.5 text-[14px] leading-none text-mute">
                  <span data-stat="matches_played" className="index text-[17px] text-ink">
                    {entry.matches_played}
                  </span>
                  {entry.matches_played === 1 ? 'match played' : 'matches played'}
                </span>
              </div>
              <div className="flex shrink-0 flex-col items-end gap-1">
                <span data-stat="wins" className="index text-[32px] leading-[0.85]">
                  {entry.wins}
                </span>
                <span className="text-[13px] leading-none font-medium text-mute">{entry.wins === 1 ? 'win' : 'wins'}</span>
              </div>
            </div>
            <dl className="grid grid-cols-4 gap-x-2">
              {STATS.map((stat) => (
                <div key={stat.key} className="flex min-w-0 flex-col-reverse justify-end gap-0.5">
                  <dt className="text-[12px] leading-[1.15] font-medium text-mute">{stat.label}</dt>
                  <dd data-stat={stat.key} className="index text-[17px] leading-none">
                    {statValue(entry, stat.key)}
                  </dd>
                </div>
              ))}
            </dl>
          </li>
        ))}
      </ol>
    </Panel>
  )
}
