import { describe, expect, it } from 'vitest'
import type { Card, ClaimEntry, MatchView, Rank, Seat, Snapshot } from '../protocol'
import {
  availableActions,
  buildStacks,
  cardLabel,
  claimLine,
  claimText,
  clearSelection,
  dropCard,
  liftFromStack,
  liftedCards,
  orderOpponents,
  placeLabel,
  pruneSelection,
  rankCount,
  rankPlural,
  roundRankBadge,
  stackLabel,
  turnText,
  yourStatusText,
} from './logic'

function card(id: number, rank: Rank | null, suit: Card['suit'] = rank === null ? null : 'S'): Card {
  return { id, rank, suit }
}

function seat(player_id: string, extra: Partial<Seat> = {}): Seat {
  return {
    player_id,
    nickname: player_id.toUpperCase(),
    card_count: 5,
    connected: true,
    status: 'active',
    place: null,
    ...extra,
  }
}

function snapshot(match: Partial<MatchView> | null, you = 'b'): Snapshot {
  return {
    code: 'ABCD',
    phase: 'playing',
    host: 'a',
    settings: { turn_timer: null },
    you,
    members: [],
    match:
      match === null
        ? null
        : {
            seats: [seat('a'), seat('b'), seat('c')],
            lead: 'a',
            turn: 'a',
            challenge_right: null,
            last_placer: null,
            round_rank: null,
            pile_count: 0,
            claim_log: [],
            hand: [],
            podium_size: 1,
            is_over: false,
            ranking: null,
            ...match,
          },
  }
}

describe('buildStacks', () => {
  it('orders 2 to A then jokers, with counts and suits', () => {
    const hand = [
      card(9, null),
      card(1, 'A', 'H'),
      card(5, '10', 'D'),
      card(3, 'K', 'S'),
      card(2, '2', 'C'),
      card(7, 'K', 'H'),
      card(4, null),
      card(6, 'K', 'D'),
      card(8, 'J', 'S'),
    ]
    const stacks = buildStacks(hand)
    expect(stacks.map((s) => s.key)).toEqual(['2', '10', 'J', 'K', 'A', 'joker'])
    const kings = stacks[3]
    expect(kings.cards.map((c) => c.id)).toEqual([3, 6, 7])
    expect(kings.cards.map((c) => c.suit)).toEqual(['S', 'D', 'H'])
    expect(stackLabel(kings)).toBe('K ×3')
    const jokers = stacks[5]
    expect(jokers.rank).toBeNull()
    expect(jokers.cards.map((c) => c.id)).toEqual([4, 9])
    expect(stackLabel(jokers)).toBe('Joker ×2')
  })

  it('returns no stacks for an empty hand', () => {
    expect(buildStacks([])).toEqual([])
  })

  it('handles a 54-card hand as 14 stacks', () => {
    const suits = ['S', 'H', 'D', 'C'] as const
    const ranks: Rank[] = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    const hand: Card[] = []
    let id = 0
    for (const r of ranks) for (const s of suits) hand.push(card(id++, r, s))
    hand.push(card(id++, null), card(id++, null))
    const stacks = buildStacks(hand)
    expect(stacks).toHaveLength(14)
    expect(stacks.reduce((n, s) => n + s.cards.length, 0)).toBe(54)
  })

  it('labels cards', () => {
    expect(cardLabel(card(1, 'K', 'H'))).toBe('K♥')
    expect(cardLabel(card(2, '10', 'C'))).toBe('10♣')
    expect(cardLabel(card(3, null))).toBe('Joker')
  })
})

describe('selection', () => {
  const hand = [card(4, 'K', 'S'), card(2, 'K', 'H'), card(9, 'K', 'D'), card(1, '3', 'C')]
  const kings = buildStacks(hand).find((s) => s.key === 'K')!

  it('adds the lowest unselected id in the stack', () => {
    let sel = liftFromStack([], kings)
    expect(sel).toEqual([2])
    sel = liftFromStack(sel, kings)
    expect(sel).toEqual([2, 4])
    sel = dropCard(sel, 2)
    expect(sel).toEqual([4])
    sel = liftFromStack(sel, kings)
    expect(sel).toEqual([4, 2])
    sel = liftFromStack(sel, kings)
    expect(sel).toEqual([4, 2, 9])
  })

  it('does nothing when the stack is fully lifted', () => {
    const full = [2, 4, 9]
    expect(liftFromStack(full, kings)).toBe(full)
  })

  it('removes and clears', () => {
    expect(dropCard([2, 4, 9], 4)).toEqual([2, 9])
    expect(dropCard([2], 7)).toEqual([2])
    expect(clearSelection()).toEqual([])
  })

  it('prunes ids that left the hand', () => {
    expect(pruneSelection([2, 4, 1], [card(4, 'K'), card(1, '3')])).toEqual([4, 1])
    const kept = [4]
    expect(pruneSelection(kept, hand)).toBe(kept)
    expect(pruneSelection([2, 4], [])).toEqual([])
  })

  it('lists lifted cards in selection order', () => {
    expect(liftedCards([9, 1], hand).map((c) => c.id)).toEqual([9, 1])
    expect(liftedCards([9, 100], hand).map((c) => c.id)).toEqual([9])
  })
})

describe('orderOpponents', () => {
  const seats = ['a', 'b', 'c', 'd', 'e'].map((p) => seat(p))

  it('starts after you and wraps, excluding you', () => {
    expect(orderOpponents(seats, 'c').map((s) => s.player_id)).toEqual(['d', 'e', 'a', 'b'])
    expect(orderOpponents(seats, 'a').map((s) => s.player_id)).toEqual(['b', 'c', 'd', 'e'])
    expect(orderOpponents(seats, 'e').map((s) => s.player_id)).toEqual(['a', 'b', 'c', 'd'])
  })

  it('keeps every seat when you have none', () => {
    expect(orderOpponents(seats, 'zz').map((s) => s.player_id)).toEqual(['a', 'b', 'c', 'd', 'e'])
  })

  it('keeps leavers and finished players in place', () => {
    const mixed = [seat('a'), seat('b', { status: 'leaver' }), seat('c', { status: 'finished', place: 1 })]
    expect(orderOpponents(mixed, 'c').map((s) => s.player_id)).toEqual(['a', 'b'])
  })
})

describe('rank names', () => {
  it('gives upper-case plurals for the badge', () => {
    const expected: Record<Rank, string> = {
      '2': 'TWOS',
      '3': 'THREES',
      '4': 'FOURS',
      '5': 'FIVES',
      '6': 'SIXES',
      '7': 'SEVENS',
      '8': 'EIGHTS',
      '9': 'NINES',
      '10': 'TENS',
      J: 'JACKS',
      Q: 'QUEENS',
      K: 'KINGS',
      A: 'ACES',
    }
    for (const [rank, name] of Object.entries(expected)) expect(rankPlural(rank as Rank)).toBe(name)
  })

  it('shows "No call yet" before the call', () => {
    expect(roundRankBadge(null)).toBe('No call yet')
    expect(roundRankBadge('K')).toBe('KINGS')
  })

  it('counts ranks for claim text', () => {
    expect(rankCount(3, 'K')).toBe('3 Kings')
    expect(rankCount(1, 'K')).toBe('1 King')
    expect(rankCount(2, '10')).toBe('2 Tens')
    expect(rankCount(1, '6')).toBe('1 Six')
    expect(rankCount(4, '6')).toBe('4 Sixes')
    expect(rankCount(1, 'A')).toBe('1 Ace')
  })

  it('gives ordinal places', () => {
    expect([1, 2, 3, 4, 11, 12, 13, 21].map(placeLabel)).toEqual(['1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st'])
  })
})

describe('claim log lines', () => {
  const seats = [seat('r', { nickname: 'Ravi' }), seat('s', { nickname: 'Asha' })]
  const play = (extra: Partial<ClaimEntry> = {}): ClaimEntry => ({
    player: 'r',
    kind: 'play',
    count: 3,
    call: false,
    timed_out: false,
    ...extra,
  })

  it('writes plays with the round rank', () => {
    expect(claimLine(play(), seats, 'K')).toBe('Ravi: 3 Kings')
    expect(claimLine(play({ count: 1 }), seats, 'K')).toBe('Ravi: 1 King')
  })

  it('marks the call', () => {
    expect(claimLine(play({ call: true, count: 2 }), seats, '10')).toBe('Ravi: 2 Tens (call)')
  })

  it('writes passes and timeouts', () => {
    const pass: ClaimEntry = { player: 's', kind: 'pass', count: null, call: false, timed_out: false }
    expect(claimLine(pass, seats, 'K')).toBe('Asha: pass')
    expect(claimLine({ ...pass, timed_out: true }, seats, 'K')).toBe('Asha: pass (timed out)')
    expect(claimLine(play({ call: true, count: 1, timed_out: true }), seats, '7')).toBe('Ravi: 1 Seven (call) (timed out)')
  })

  it('falls back to card count without a rank and to the id without a seat', () => {
    expect(claimText(play({ count: 2 }), null)).toBe('2 cards')
    expect(claimLine(play({ player: 'zz', count: 1 }), seats, 'Q')).toBe('zz: 1 Queen')
  })
})

describe('availableActions', () => {
  it('offers Call only to the lead on an empty pile with cards lifted', () => {
    const snap = snapshot({ lead: 'b', turn: 'b', pile_count: 0 })
    expect(availableActions(snap, 0)).toEqual({ call: false, play: false, pass: false, challenge: false, leave: 'confirm' })
    expect(availableActions(snap, 2)).toEqual({ call: true, play: false, pass: false, challenge: false, leave: 'confirm' })
  })

  it('offers nothing to the lead when it is not their turn', () => {
    const snap = snapshot({ lead: 'b', turn: 'a', pile_count: 0 })
    expect(availableActions(snap, 2).call).toBe(false)
  })

  it('offers Play and Pass on your turn with a pile', () => {
    const snap = snapshot({ lead: 'a', turn: 'b', pile_count: 3, round_rank: 'K' })
    expect(availableActions(snap, 0)).toEqual({ call: false, play: false, pass: true, challenge: false, leave: 'confirm' })
    expect(availableActions(snap, 1)).toEqual({ call: false, play: true, pass: true, challenge: false, leave: 'confirm' })
  })

  it('lets the lead play or pass once the pile has cards', () => {
    const snap = snapshot({ lead: 'b', turn: 'b', pile_count: 4, round_rank: 'K' })
    expect(availableActions(snap, 1)).toMatchObject({ call: false, play: true, pass: true })
  })

  it('offers Challenge to the challenge-right holder', () => {
    const snap = snapshot({ turn: 'b', challenge_right: 'b', pile_count: 2, round_rank: 'K' })
    expect(availableActions(snap, 0)).toMatchObject({ challenge: true, pass: true })
    const other = snapshot({ turn: 'c', challenge_right: 'c', pile_count: 2, round_rank: 'K' })
    expect(availableActions(other, 1)).toEqual({ call: false, play: false, pass: false, challenge: false, leave: 'confirm' })
  })

  it('gives a finished player a plain Leave and no turn actions', () => {
    const snap = snapshot({
      seats: [seat('a'), seat('b', { status: 'finished', place: 1, card_count: 0 }), seat('c')],
      turn: 'a',
      pile_count: 2,
    })
    expect(availableActions(snap, 0)).toEqual({ call: false, play: false, pass: false, challenge: false, leave: 'plain' })
  })

  it('keeps a confirmed Leave for a pending player', () => {
    const snap = snapshot({ seats: [seat('a'), seat('b', { status: 'pending', card_count: 0 }), seat('c')] })
    expect(availableActions(snap, 0).leave).toBe('confirm')
  })

  it('offers no turn actions once the match is over', () => {
    const snap = snapshot({ turn: 'b', challenge_right: 'b', pile_count: 2, is_over: true })
    expect(availableActions(snap, 2)).toMatchObject({ call: false, play: false, pass: false, challenge: false })
  })

  it('handles a snapshot without a match', () => {
    expect(availableActions(snapshot(null), 0)).toEqual({ call: false, play: false, pass: false, challenge: false, leave: 'plain' })
  })
})

describe('status text', () => {
  it('describes your own seat', () => {
    const hand = [card(1, 'K'), card(2, '3')]
    expect(yourStatusText(snapshot({ hand }))).toBe('B · 2 cards')
    expect(
      yourStatusText(snapshot({ hand: [], seats: [seat('a'), seat('b', { status: 'pending', card_count: 0 })] })),
    ).toBe('B · 0 cards · Last cards!')
    expect(
      yourStatusText(snapshot({ hand: [], seats: [seat('a'), seat('b', { status: 'finished', place: 2, card_count: 0 })] })),
    ).toBe('B · 0 cards · 🏁 2nd')
    expect(yourStatusText(snapshot({ hand: [card(1, 'K')] }))).toBe('B · 1 card')
  })

  it('names whose turn it is', () => {
    expect(turnText(snapshot({ turn: 'b' }))).toBe('Your turn')
    expect(turnText(snapshot({ turn: 'a' }))).toBe("A's turn")
    expect(turnText(snapshot({ turn: null }))).toBe('')
  })
})
