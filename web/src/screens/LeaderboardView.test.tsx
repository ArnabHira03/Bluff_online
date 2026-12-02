import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { LeaderboardEntry, MatchRecord, MatchRecordPlayer } from '../protocol'
import { LeaderboardView, type LeaderboardState } from './LeaderboardView'

const render = (state: LeaderboardState) => renderToStaticMarkup(<LeaderboardView state={state} onBack={() => {}} />)

const entry = (nickname: string, average_finish: number): LeaderboardEntry => ({
  nickname,
  matches_played: 3,
  wins: 2,
  average_finish,
  successful_challenges: 4,
  caught_bluffing: 5,
  bluffs_got_away: 6,
})

const player = (
  nickname: string,
  result: MatchRecordPlayer['result'],
  placement: number | null,
): MatchRecordPlayer => ({
  nickname,
  seat: 0,
  result,
  placement,
  successful_challenges: 0,
  caught_bluffing: 0,
  bluffs_got_away: 0,
})

const match = (id: number, players: MatchRecordPlayer[]): MatchRecord => ({
  id,
  started_at: '2026-12-02T10:00:00Z',
  ended_at: '2026-12-02T10:15:04Z',
  player_count: players.length,
  players,
})

describe('LeaderboardView', () => {
  it('shows a single loading state', () => {
    const html = render({ kind: 'loading' })
    expect(html).toContain('data-testid="screen-leaderboard"')
    expect(html).toContain('Loading…')
    expect(html).not.toContain('leaderboard-empty')
    expect(html).toContain('Back')
  })

  it('shows the error message', () => {
    const html = render({ kind: 'error', message: 'could not reach the server' })
    expect(html).toContain('could not reach the server')
    expect(html).not.toContain('Loading…')
  })

  it('shows the empty text and no matches section', () => {
    const html = render({ kind: 'ready', entries: [], matches: [] })
    expect(html).toContain('data-testid="leaderboard-empty"')
    expect(html).toContain('No matches played yet')
    expect(html).not.toContain('Recent matches')
    expect(html).not.toContain('leaderboard-row')
  })

  it('lists standings in server order with ranks and stats', () => {
    const html = render({ kind: 'ready', entries: [entry('Zed', 1), entry('Amy', 2.5)], matches: [] })
    const rows = html.match(/<tr data-testid="leaderboard-row"[^>]*>.*?<\/tr>/g) ?? []
    expect(rows).toHaveLength(2)
    expect(rows[0]).toContain('data-nickname="Zed"')
    expect(rows[0]).toContain('<td class="border-b px-2 py-1 whitespace-nowrap">1</td>')
    expect(rows[0]).toContain('>1.00<')
    expect(rows[1]).toContain('data-nickname="Amy"')
    expect(rows[1]).toContain('>2</td>')
    expect(rows[1]).toContain('>2.50<')
    for (const value of ['>3<', '>4<', '>5<', '>6<']) expect(rows[1]).toContain(value)
    expect(html).toContain('overflow-x-auto')
    expect(html).not.toContain('leaderboard-empty')
  })

  it('lists recent matches newest first with player results', () => {
    const html = render({
      kind: 'ready',
      entries: [entry('Amy', 1)],
      matches: [
        match(9, [player('Amy', 'placed', 1), player('Bob', 'unplaced', null), player('Cid', 'leaver', null)]),
        match(4, [player('Bob', 'placed', 1), player('Amy', 'placed', 2), player('Cid', 'unplaced', null)]),
      ],
    })
    const matchRows = [...html.matchAll(/data-testid="match-row" data-match-id="(\d+)"/g)].map((found) => found[1])
    expect(matchRows).toEqual(['9', '4'])
    const first = html.slice(html.indexOf('data-match-id="9"'), html.indexOf('data-match-id="4"'))
    expect(first).toContain('3 players')
    expect(first).toContain(new Date('2026-12-02T10:15:04Z').toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }))
    const players = [...first.matchAll(/data-testid="match-player" data-nickname="(\w+)" data-result="(\w+)"[^>]*><span>\w+<\/span><span[^>]*>([^<]+)</g)].map(
      (found) => [found[1], found[2], found[3]],
    )
    expect(players).toEqual([
      ['Amy', 'placed', '1st'],
      ['Bob', 'unplaced', 'unplaced'],
      ['Cid', 'leaver', 'left'],
    ])
  })
})
