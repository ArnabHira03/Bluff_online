import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../api'
import type { MatchRecordPlayer } from '../protocol'
import {
  averageFinishLabel,
  endedAtLabel,
  loadErrorMessage,
  loadLeaderboardData,
  matchPlayerLabel,
  playerCountLabel,
} from './leaderboardFormat'

const player = (result: MatchRecordPlayer['result'], placement: number | null): MatchRecordPlayer => ({
  nickname: 'n',
  seat: 0,
  result,
  placement,
  successful_challenges: 0,
  caught_bluffing: 0,
  bluffs_got_away: 0,
})

describe('leaderboard labels', () => {
  it('shows the average finish with two decimals', () => {
    expect(averageFinishLabel(1)).toBe('1.00')
    expect(averageFinishLabel(2.5)).toBe('2.50')
    expect(averageFinishLabel(3.33)).toBe('3.33')
  })

  it('labels match players by place, unplaced or left', () => {
    expect([1, 2, 3, 4, 11, 12, 13, 21].map((place) => matchPlayerLabel(player('placed', place)))).toEqual([
      '1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st',
    ])
    expect(matchPlayerLabel(player('unplaced', null))).toBe('unplaced')
    expect(matchPlayerLabel(player('leaver', null))).toBe('left')
    expect(matchPlayerLabel(player('placed', null))).toBe('unplaced')
  })

  it('formats the end time in local time', () => {
    const iso = '2026-12-02T10:15:04Z'
    expect(endedAtLabel(iso)).toBe(new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }))
    expect(endedAtLabel('not a date')).toBe('not a date')
  })

  it('counts players', () => {
    expect(playerCountLabel(1)).toBe('1 player')
    expect(playerCountLabel(3)).toBe('3 players')
  })

  it('uses the ApiError message or a generic one', () => {
    expect(loadErrorMessage(new ApiError(500, 'database down'))).toBe('database down')
    expect(loadErrorMessage(new Error('boom'))).toBe('something went wrong')
    expect(loadErrorMessage('x')).toBe('something went wrong')
  })
})

describe('loadLeaderboardData', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('requests both lists in parallel', async () => {
    const pending: Array<() => void> = []
    const fetchMock = vi.fn(
      (path: string) =>
        new Promise<Response>((resolve) => {
          pending.push(() => resolve(new Response(JSON.stringify(path === '/api/leaderboard' ? ['a'] : ['b']))))
        }),
    )
    vi.stubGlobal('fetch', fetchMock)
    const result = loadLeaderboardData()
    await Promise.resolve()
    expect(fetchMock.mock.calls.map((call) => call[0])).toEqual(['/api/leaderboard', '/api/matches'])
    for (const resolve of pending) resolve()
    await expect(result).resolves.toEqual({ entries: ['a'], matches: ['b'] })
  })

  it('fails when either request fails', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string) =>
        path === '/api/matches'
          ? new Response(JSON.stringify({ detail: 'matches unavailable' }), { status: 500 })
          : new Response('[]'),
      ),
    )
    await expect(loadLeaderboardData()).rejects.toMatchObject({ message: 'matches unavailable' })
  })
})
