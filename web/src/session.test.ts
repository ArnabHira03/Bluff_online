import { describe, expect, it } from 'vitest'
import {
  NICKNAME_KEY,
  SEATS_KEY,
  forgetSeat,
  getSeat,
  normalizeCode,
  readNickname,
  readSeats,
  roomFromSearch,
  roomPath,
  saveSeat,
  shareLink,
  socketUrl,
  writeNickname,
  type StorageLike,
} from './session'

function memoryStorage(initial: Record<string, string> = {}): StorageLike & { data: Map<string, string> } {
  const data = new Map(Object.entries(initial))
  return {
    data,
    getItem: (key) => data.get(key) ?? null,
    setItem: (key, value) => {
      data.set(key, value)
    },
    removeItem: (key) => {
      data.delete(key)
    },
  }
}

describe('nickname', () => {
  it('is empty when nothing is stored', () => {
    expect(readNickname(memoryStorage())).toBe('')
  })

  it('round-trips through storage under bluff.nickname', () => {
    const storage = memoryStorage()
    writeNickname(storage, 'Asha')
    expect(storage.data.get(NICKNAME_KEY)).toBe('Asha')
    expect(readNickname(storage)).toBe('Asha')
  })
})

describe('seats', () => {
  it('saves and reads a seat by code', () => {
    const storage = memoryStorage()
    saveSeat(storage, 'KX7Q', { token: 't1', player_id: 'p1' })
    expect(getSeat(storage, 'KX7Q')).toEqual({ token: 't1', player_id: 'p1' })
    expect(JSON.parse(storage.data.get(SEATS_KEY)!)).toEqual({ KX7Q: { token: 't1', player_id: 'p1' } })
  })

  it('matches codes in any case', () => {
    const storage = memoryStorage()
    saveSeat(storage, 'kx7q', { token: 't1', player_id: 'p1' })
    expect(getSeat(storage, ' Kx7Q ')).toEqual({ token: 't1', player_id: 'p1' })
  })

  it('keeps seats for other rooms', () => {
    const storage = memoryStorage()
    saveSeat(storage, 'AAAA', { token: 'a', player_id: 'pa' })
    saveSeat(storage, 'BBBB', { token: 'b', player_id: 'pb' })
    forgetSeat(storage, 'AAAA')
    expect(getSeat(storage, 'AAAA')).toBeNull()
    expect(getSeat(storage, 'BBBB')).toEqual({ token: 'b', player_id: 'pb' })
  })

  it('overwrites an existing seat for the same code', () => {
    const storage = memoryStorage()
    saveSeat(storage, 'AAAA', { token: 'a', player_id: 'pa' })
    saveSeat(storage, 'AAAA', { token: 'b', player_id: 'pb' })
    expect(getSeat(storage, 'AAAA')).toEqual({ token: 'b', player_id: 'pb' })
  })

  it('returns null for an unknown code', () => {
    expect(getSeat(memoryStorage(), 'ZZZZ')).toBeNull()
  })

  it('tolerates corrupt or malformed storage', () => {
    expect(readSeats(memoryStorage({ [SEATS_KEY]: 'not json' }))).toEqual({})
    expect(readSeats(memoryStorage({ [SEATS_KEY]: '[1,2]' }))).toEqual({})
    expect(readSeats(memoryStorage({ [SEATS_KEY]: 'null' }))).toEqual({})
    expect(
      readSeats(memoryStorage({ [SEATS_KEY]: JSON.stringify({ A: { token: 1 }, B: { token: 't', player_id: 'p' } }) })),
    ).toEqual({ B: { token: 't', player_id: 'p' } })
  })

  it('forgetting a seat in corrupt storage leaves valid empty storage', () => {
    const storage = memoryStorage({ [SEATS_KEY]: '{oops' })
    forgetSeat(storage, 'AAAA')
    expect(readSeats(storage)).toEqual({})
  })
})

describe('urls', () => {
  it('normalizes codes', () => {
    expect(normalizeCode(' kx7q ')).toBe('KX7Q')
  })

  it('reads the room from the query string', () => {
    expect(roomFromSearch('?room=kx7q')).toBe('KX7Q')
    expect(roomFromSearch('?other=1&room=AB12')).toBe('AB12')
    expect(roomFromSearch('')).toBeNull()
    expect(roomFromSearch('?room=')).toBeNull()
    expect(roomFromSearch('?room=%20%20')).toBeNull()
  })

  it('builds the room path and share link', () => {
    expect(roomPath(null)).toBe('/')
    expect(roomPath('KX7Q')).toBe('/?room=KX7Q')
    expect(shareLink('http://192.168.1.5:5173', 'KX7Q')).toBe('http://192.168.1.5:5173/?room=KX7Q')
    expect(shareLink('https://abc.trycloudflare.com', 'KX7Q')).toBe('https://abc.trycloudflare.com/?room=KX7Q')
  })

  it('builds the socket url matching the page scheme', () => {
    expect(socketUrl({ protocol: 'http:', host: 'localhost:5173' }, 'KX7Q', 'tok')).toBe(
      'ws://localhost:5173/ws/rooms/KX7Q?token=tok',
    )
    expect(socketUrl({ protocol: 'https:', host: 'abc.trycloudflare.com' }, 'KX7Q', 'a-b_c')).toBe(
      'wss://abc.trycloudflare.com/ws/rooms/KX7Q?token=a-b_c',
    )
    expect(socketUrl({ protocol: 'http:', host: 'h' }, 'KX7Q', 'a+b/c=')).toBe('ws://h/ws/rooms/KX7Q?token=a%2Bb%2Fc%3D')
  })
})
