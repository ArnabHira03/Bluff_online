import type { LeaderboardEntry, MatchRecord } from '../protocol'
import { panelSurface } from './leaderboard/Panel'
import { RecentMatches } from './leaderboard/RecentMatches'
import { Standings } from './leaderboard/Standings'

export type LeaderboardState =
  | { kind: 'loading' }
  | { kind: 'error'; message: string }
  | { kind: 'ready'; entries: LeaderboardEntry[]; matches: MatchRecord[] }

function TinyBack({ className = '' }: { className?: string }) {
  return (
    <span className={`block h-[52px] w-[38px] rounded-[7px] bg-stock p-1 shadow-card ${className}`} aria-hidden="true">
      <span className="back-pattern block h-full rounded-[4px] border-2 border-navy" />
    </span>
  )
}

function Loading() {
  return (
    <div className={`${panelSurface} flex flex-col items-center gap-4 px-4 py-10`} role="status">
      <span className="relative flex h-[58px] w-[70px] justify-center" aria-hidden="true">
        <TinyBack className="absolute left-1 -rotate-12 motion-safe:animate-pulse" />
        <TinyBack className="absolute right-1 rotate-6 motion-safe:animate-pulse" />
      </span>
      <p className="text-[15px] font-medium text-mute">Loading…</p>
    </div>
  )
}

function Failed({ message }: { message: string }) {
  return (
    <div className={`${panelSurface} flex items-center gap-4 px-4 py-6`} role="alert">
      <TinyBack className="shrink-0 -rotate-6" />
      <div className="flex min-w-0 flex-col gap-1">
        <p className="text-[16px] font-semibold">Couldn’t load the leaderboard</p>
        <p className="text-[15px] break-words text-mute">{message}</p>
      </div>
    </div>
  )
}

function Empty() {
  return (
    <div className={`${panelSurface} flex flex-col items-center gap-4 px-4 py-10 text-center`}>
      <span className="flex gap-2.5" aria-hidden="true">
        {[1, 2, 3].map((slot) => (
          <span key={slot} className="block h-[56px] w-10 rounded-[7px] border-2 border-dashed border-navy/35" />
        ))}
      </span>
      <div className="flex flex-col gap-1">
        <p data-testid="leaderboard-empty" className="text-[17px] font-semibold">
          No matches played yet
        </p>
        <p className="text-[15px] text-mute text-pretty">Finish a match and the names are dealt in here.</p>
      </div>
    </div>
  )
}

export function LeaderboardView({ state, onBack }: { state: LeaderboardState; onBack: () => void }) {
  return (
    <main data-testid="screen-leaderboard" className="bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col font-sans text-ink">
      <div className="relative flex h-14 items-center px-3">
        <button
          type="button"
          className="relative z-10 -ml-1 flex min-h-11 shrink-0 items-center gap-0.5 rounded-lg pr-2 pl-1 text-[15px] font-medium text-mute active:text-ink"
          onClick={onBack}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true" className="size-4">
            <path d="M10 3.5L5.5 8l4.5 4.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" fill="none" />
          </svg>
          Back
        </button>
        <h1 className="absolute inset-x-0 text-center text-[20px] leading-none font-bold">Leaderboard</h1>
      </div>
      <div className="flex flex-1 flex-col gap-3 px-3 pt-1 pb-[max(16px,env(safe-area-inset-bottom))]">
        {state.kind === 'loading' && <Loading />}
        {state.kind === 'error' && <Failed message={state.message} />}
        {state.kind === 'ready' && (
          <>
            {state.entries.length === 0 ? <Empty /> : <Standings entries={state.entries} />}
            {state.matches.length > 0 && <RecentMatches matches={state.matches} />}
          </>
        )}
      </div>
    </main>
  )
}
