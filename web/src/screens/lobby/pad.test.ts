import { describe, expect, it } from 'vitest'
import { nextTimerIndex, padLines } from './pad'

const member = (id: string) => ({ player_id: id, nickname: id, connected: true })

describe('padLines', () => {
  it('fills lines in order and leaves the rest blank', () => {
    const lines = padLines([member('a'), member('b')], 12)
    expect(lines).toHaveLength(12)
    expect(lines.map((line) => line.number)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    expect(lines[0].member?.player_id).toBe('a')
    expect(lines[1].member?.player_id).toBe('b')
    expect(lines.slice(2).every((line) => line.member === null)).toBe(true)
  })

  it('never drops a member past the pad size', () => {
    expect(padLines([member('a'), member('b'), member('c')], 2)).toHaveLength(3)
  })
})

describe('nextTimerIndex', () => {
  it('wraps arrows and jumps with Home and End', () => {
    expect(nextTimerIndex(3, 'ArrowRight', 4)).toBe(0)
    expect(nextTimerIndex(0, 'ArrowLeft', 4)).toBe(3)
    expect(nextTimerIndex(1, 'ArrowDown', 4)).toBe(2)
    expect(nextTimerIndex(2, 'Home', 4)).toBe(0)
    expect(nextTimerIndex(0, 'End', 4)).toBe(3)
    expect(nextTimerIndex(0, 'Enter', 4)).toBeNull()
  })
})
