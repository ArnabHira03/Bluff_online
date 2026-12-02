import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, errorDetail, getLeaderboard, getMatches } from './api'
import type { LeaderboardEntry, MatchRecord } from './protocol'

describe('errorDetail', () => {
  it('uses the server detail string', () => {
    expect(errorDetail(409, { detail: 'nickname taken' })).toBe('nickname taken')
    expect(errorDetail(404, { detail: 'room not found' })).toBe('room not found')
  })

  it('uses the first validation message for list details', () => {
    expect(errorDetail(422, { detail: [{ msg: 'Field required', loc: ['body', 'nickname'] }] })).toBe('Field required')
  })

  it('falls back to the status', () => {
    expect(errorDetail(500, null)).toBe('request failed (500)')
    expect(errorDetail(502, { detail: '' })).toBe('request failed (502)')
    expect(errorDetail(422, { detail: [] })).toBe('request failed (422)')
  })
})

function stubFetch(status: number, body: unknown) {
  const fetchMock = vi.fn(async () => new Response(JSON.stringify(body), { status }))
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

describe('stats calls', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  const entry: LeaderboardEntry = {
    nickname: 'Ann',
    matches_played: 2,
    wins: 1,
    average_finish: 1.5,
    successful_challenges: 3,
    caught_bluffing: 1,
    bluffs_got_away: 4,
  }

  const match: MatchRecord = {
    id: 7,
    started_at: '2026-12-02T10:00:00Z',
    ended_at: '2026-12-02T10:15:04Z',
    player_count: 3,
    players: [],
  }

  it('gets the leaderboard', async () => {
    const fetchMock = stubFetch(200, [entry])
    await expect(getLeaderboard()).resolves.toEqual([entry])
    expect(fetchMock).toHaveBeenCalledWith('/api/leaderboard', undefined)
  })

  it('gets matches without a limit by default', async () => {
    const fetchMock = stubFetch(200, [match])
    await expect(getMatches()).resolves.toEqual([match])
    expect(fetchMock).toHaveBeenCalledWith('/api/matches', undefined)
  })

  it('passes the limit when given', async () => {
    const fetchMock = stubFetch(200, [])
    await expect(getMatches(5)).resolves.toEqual([])
    expect(fetchMock).toHaveBeenCalledWith('/api/matches?limit=5', undefined)
  })

  it('raises the server detail as an ApiError', async () => {
    stubFetch(422, { detail: [{ msg: 'Input should be less than or equal to 100' }] })
    const caught = await getMatches(500).catch((error: unknown) => error)
    expect(caught).toBeInstanceOf(ApiError)
    expect((caught as ApiError).status).toBe(422)
    expect((caught as ApiError).message).toBe('Input should be less than or equal to 100')
  })

  it('reports an unreachable server', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => {
      throw new TypeError('network')
    }))
    await expect(getLeaderboard()).rejects.toMatchObject({ status: 0, message: 'could not reach the server' })
  })
})
