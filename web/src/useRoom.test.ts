import { describe, expect, it } from 'vitest'
import { CLOSE_INVALID, CLOSE_KICKED, CLOSE_NORMAL, CLOSE_REPLACED } from './protocol'
import { classifyClose, createStamper, parseServerMessage, reconnectDelay } from './useRoom'

describe('createStamper', () => {
  it('starts at 1 and increases by 1', () => {
    const stamp = createStamper()
    expect(stamp({ type: 'start' })).toEqual({ type: 'start', seq: 1 })
    expect(stamp({ type: 'pass' })).toEqual({ type: 'pass', seq: 2 })
    expect(stamp({ type: 'kick', player_id: 'abc' })).toEqual({ type: 'kick', player_id: 'abc', seq: 3 })
  })

  it('starts again at 1 for every new socket', () => {
    const first = createStamper()
    first({ type: 'pass' })
    first({ type: 'pass' })
    const second = createStamper()
    expect(second({ type: 'pass' }).seq).toBe(1)
  })

  it('does not mutate the action', () => {
    const action = { type: 'play' as const, card_ids: [1, 2] }
    createStamper()(action)
    expect(action).toEqual({ type: 'play', card_ids: [1, 2] })
  })
})

describe('reconnectDelay', () => {
  it('waits 1 s, 2 s, then every 3 s', () => {
    expect([0, 1, 2, 3, 4, 10].map(reconnectDelay)).toEqual([1000, 2000, 3000, 3000, 3000, 3000])
  })
})

describe('classifyClose', () => {
  it('treats 4000 as replaced', () => {
    expect(classifyClose(CLOSE_REPLACED, false)).toBe('replaced')
  })

  it('treats 4001 as invalid and 4003 as kicked', () => {
    expect(classifyClose(CLOSE_INVALID, false)).toBe('invalid')
    expect(classifyClose(CLOSE_KICKED, false)).toBe('kicked')
    expect(classifyClose(CLOSE_KICKED, true)).toBe('kicked')
  })

  it('treats any close after our own leave as left', () => {
    expect(classifyClose(CLOSE_NORMAL, true)).toBe('left')
    expect(classifyClose(1006, true)).toBe('left')
  })

  it('retries on any other close', () => {
    expect(classifyClose(CLOSE_NORMAL, false)).toBe('retry')
    expect(classifyClose(1006, false)).toBe('retry')
    expect(classifyClose(1011, false)).toBe('retry')
  })
})

describe('parseServerMessage', () => {
  it('parses messages with a type', () => {
    expect(parseServerMessage('{"type":"turn_toast"}')).toEqual({ type: 'turn_toast' })
    expect(parseServerMessage('{"type":"error","seq":3,"message":"not host"}')).toEqual({
      type: 'error',
      seq: 3,
      message: 'not host',
    })
  })

  it('rejects junk', () => {
    expect(parseServerMessage('nope')).toBeNull()
    expect(parseServerMessage('[]')).toBeNull()
    expect(parseServerMessage('{"kind":"x"}')).toBeNull()
    expect(parseServerMessage(42)).toBeNull()
  })
})
