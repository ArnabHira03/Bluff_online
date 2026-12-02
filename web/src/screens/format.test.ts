import { describe, expect, it } from 'vitest'
import type { Standing } from '../protocol'
import { TIMER_OPTIONS, canStart, ordinal, placeLabel, resultLabel, timerLabel, timerToValue, valueToTimer } from './format'

describe('canStart', () => {
  it('allows 3 to 12 players', () => {
    expect([1, 2, 3, 4, 12, 13].map(canStart)).toEqual([false, false, true, true, true, false])
  })
})

describe('timer', () => {
  it('offers Off, 15, 30 and 60', () => {
    expect(TIMER_OPTIONS.map(timerLabel)).toEqual(['Off', '15 s', '30 s', '60 s'])
  })

  it('round-trips select values', () => {
    for (const option of TIMER_OPTIONS) expect(valueToTimer(timerToValue(option))).toBe(option)
    expect(valueToTimer('garbage')).toBeNull()
  })
})

describe('ranking labels', () => {
  const standing = (result: Standing['result'], place: number | null): Standing => ({
    player_id: 'p',
    nickname: 'n',
    result,
    place,
  })

  it('formats ordinals', () => {
    expect([1, 2, 3, 4, 11, 12, 13, 21, 22, 23].map(ordinal)).toEqual([
      '1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st', '22nd', '23rd',
    ])
  })

  it('labels places and results', () => {
    expect(placeLabel(standing('placed', 2))).toBe('2nd')
    expect(placeLabel(standing('unplaced', null))).toBe('–')
    expect(resultLabel(standing('placed', 1))).toBe('Placed')
    expect(resultLabel(standing('unplaced', null))).toBe('Unplaced')
    expect(resultLabel(standing('leaver', null))).toBe('Leaver')
  })
})
