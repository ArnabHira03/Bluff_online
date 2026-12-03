import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import type { LeaderboardEntry, MatchRecord, MatchRecordPlayer } from '../protocol'
import { LeaderboardView, type LeaderboardState } from './LeaderboardView'

const render = (state: LeaderboardState) => renderToStaticMarkup(<LeaderboardView state={state} onBack={() => {}} />)

const text = (html: string) => html.replace(/<[^>]*>/g, '')

const stats = (row: string) =>
  Object.fromEntries([...row.matchAll(/data-stat="(\w+)"[^>]*>([^<]*)</g)].map((found) => [found[1], found[2]]))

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
    const html = render({ kind: 'ready', entries: [entry('Zed', 1), { ...entry('Amy', 2.5), matches_played: 128 }], matches: [] })
    const rows = html.split('data-testid="leaderboard-row"').slice(1)
    expect(rows).toHaveLength(2)
    expect(rows[0]).toContain('data-nickname="Zed"')
    expect(stats(rows[0])).toEqual({
      rank: '1',
      nickname: 'Zed',
      matches_played: '3',
      wins: '2',
      average_finish: '1.00',
      successful_challenges: '4',
      caught_bluffing: '5',
      bluffs_got_away: '6',
    })
    expect(rows[1]).toContain('data-nickname="Amy"')
    expect(stats(rows[1])).toMatchObject({ rank: '2', nickname: 'Amy', matches_played: '128', average_finish: '2.50' })
    for (const label of ['matches played', 'wins', 'average finish', 'successful challenges', 'caught bluffing', 'bluffs got away']) {
      expect(rows[1]).toContain(`>${label}<`)
    }
    expect(html).not.toContain('<table')
    const single = render({ kind: 'ready', entries: [{ ...entry('Solo', 1), matches_played: 1, wins: 1 }], matches: [] })
    expect(single).toContain('>match played<')
    expect(single).toContain('>win<')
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
    expect(html).toContain('Recent matches')
    const matchRows = [...html.matchAll(/data-testid="match-row" data-match-id="(\d+)"/g)].map((found) => found[1])
    expect(matchRows).toEqual(['9', '4'])
    const first = html.slice(html.indexOf('data-match-id="9"'), html.indexOf('data-match-id="4"'))
    expect(text(first)).toContain('3 players')
    expect(first).toContain(new Date('2026-12-02T10:15:04Z').toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }))
    const players = first
      .split('data-testid="match-player"')
      .slice(1)
      .map((chunk) => {
        const found = /^ data-nickname="(\w+)" data-result="(\w+)"/.exec(chunk)
        return [found?.[1], found?.[2], text(chunk.slice(0, chunk.indexOf('</li>')))]
      })
    expect(players).toEqual([
      ['Amy', 'placed', expect.stringContaining('1st')],
      ['Bob', 'unplaced', expect.stringContaining('unplaced')],
      ['Cid', 'leaver', expect.stringContaining('left')],
    ])
    const second = html.slice(html.indexOf('data-match-id="4"'))
    expect(text(second)).toContain('2nd')
  })
})
