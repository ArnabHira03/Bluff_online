import { describe, expect, it } from 'vitest'
import type { Standing } from '../../protocol'
import { dealHand, playersWord } from './hand'

const standing = (id: string, result: Standing['result'], place: number | null = null): Standing => ({
  player_id: id,
  nickname: id,
  result,
  place,
})

describe('dealHand', () => {
  it('puts placed players on the podium and keeps the rest in ranking order', () => {
    const ranking = [
      standing('a', 'placed', 1),
      standing('b', 'placed', 2),
      standing('c', 'placed', 3),
      standing('d', 'unplaced'),
      standing('e', 'unplaced'),
      standing('f', 'leaver'),
    ]
    const hand = dealHand(ranking)
    expect(hand.podium.map((s) => s.player_id)).toEqual(['a', 'b', 'c'])
    expect(hand.rest.map((s) => s.player_id)).toEqual(['d', 'e', 'f'])
  })

  it('handles a lone winner and an empty podium', () => {
    expect(dealHand([standing('a', 'placed', 1), standing('b', 'unplaced'), standing('c', 'unplaced')]).podium).toHaveLength(1)
    const empty = dealHand([standing('a', 'leaver'), standing('b', 'leaver')])
    expect(empty.podium).toEqual([])
    expect(empty.rest).toHaveLength(2)
  })

  it('keeps every standing exactly once', () => {
    const ranking = [standing('a', 'placed', 1), standing('b', 'unplaced'), standing('c', 'leaver')]
    const hand = dealHand(ranking)
    expect([...hand.podium, ...hand.rest]).toEqual(ranking)
  })
})

describe('playersWord', () => {
  it('counts players', () => {
    expect(playersWord(1)).toBe('player')
    expect(playersWord(12)).toBe('players')
  })
})
