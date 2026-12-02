import type { JoinResponse, LeaderboardEntry, MatchRecord } from './protocol'

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export function errorDetail(status: number, body: unknown): string {
  if (typeof body === 'object' && body !== null && 'detail' in body) {
    const detail = (body as { detail: unknown }).detail
    if (typeof detail === 'string' && detail !== '') return detail
    if (Array.isArray(detail) && detail.length > 0) {
      const first = detail[0] as { msg?: unknown }
      if (typeof first?.msg === 'string') return first.msg
    }
  }
  return `request failed (${status})`
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, init)
  } catch {
    throw new ApiError(0, 'could not reach the server')
  }
  let body: unknown = null
  try {
    body = await response.json()
  } catch {
    body = null
  }
  if (!response.ok) throw new ApiError(response.status, errorDetail(response.status, body))
  return body as T
}

function postJson<T>(path: string, payload: unknown): Promise<T> {
  return request<T>(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function createRoom(nickname: string): Promise<JoinResponse> {
  return postJson<JoinResponse>('/api/rooms', { nickname })
}

export function joinRoom(code: string, nickname: string): Promise<JoinResponse> {
  return postJson<JoinResponse>(`/api/rooms/${encodeURIComponent(code)}/join`, { nickname })
}

export function getLeaderboard(): Promise<LeaderboardEntry[]> {
  return request<LeaderboardEntry[]>('/api/leaderboard')
}

export function getMatches(limit?: number): Promise<MatchRecord[]> {
  const query = limit === undefined ? '' : `?limit=${encodeURIComponent(String(limit))}`
  return request<MatchRecord[]>(`/api/matches${query}`)
}
