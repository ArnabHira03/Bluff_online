export type StorageLike = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>

export type StoredSeat = { token: string; player_id: string }

export type Seats = Record<string, StoredSeat>

export const NICKNAME_KEY = 'bluff.nickname'
export const SEATS_KEY = 'bluff.seats'

export function normalizeCode(code: string): string {
  return code.trim().toUpperCase()
}

export function readNickname(storage: StorageLike): string {
  return storage.getItem(NICKNAME_KEY) ?? ''
}

export function writeNickname(storage: StorageLike, nickname: string): void {
  storage.setItem(NICKNAME_KEY, nickname)
}

function isSeat(value: unknown): value is StoredSeat {
  if (typeof value !== 'object' || value === null) return false
  const seat = value as Record<string, unknown>
  return typeof seat.token === 'string' && typeof seat.player_id === 'string'
}

export function readSeats(storage: StorageLike): Seats {
  const raw = storage.getItem(SEATS_KEY)
  if (!raw) return {}
  let parsed: unknown
  try {
    parsed = JSON.parse(raw)
  } catch {
    return {}
  }
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) return {}
  const seats: Seats = {}
  for (const [code, seat] of Object.entries(parsed as Record<string, unknown>)) {
    if (isSeat(seat)) seats[code] = { token: seat.token, player_id: seat.player_id }
  }
  return seats
}

export function getSeat(storage: StorageLike, code: string): StoredSeat | null {
  return readSeats(storage)[normalizeCode(code)] ?? null
}

export function saveSeat(storage: StorageLike, code: string, seat: StoredSeat): void {
  const seats = readSeats(storage)
  seats[normalizeCode(code)] = { token: seat.token, player_id: seat.player_id }
  storage.setItem(SEATS_KEY, JSON.stringify(seats))
}

export function forgetSeat(storage: StorageLike, code: string): void {
  const seats = readSeats(storage)
  delete seats[normalizeCode(code)]
  storage.setItem(SEATS_KEY, JSON.stringify(seats))
}

export function roomFromSearch(search: string): string | null {
  const room = new URLSearchParams(search).get('room')
  if (room === null) return null
  const code = normalizeCode(room)
  return code === '' ? null : code
}

export function roomPath(code: string | null): string {
  return code === null ? '/' : `/?room=${encodeURIComponent(code)}`
}

export function shareLink(origin: string, code: string): string {
  return `${origin}${roomPath(code)}`
}

export function socketUrl(location: { protocol: string; host: string }, code: string, token: string): string {
  const scheme = location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${scheme}//${location.host}/ws/rooms/${encodeURIComponent(code)}?token=${encodeURIComponent(token)}`
}

export function setRoomInUrl(code: string | null): void {
  window.history.replaceState(null, '', roomPath(code))
}
