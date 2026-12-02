import { RANKS } from '../protocol'
import type { Card, ClaimEntry, PlayerId, Rank, Seat, Snapshot, Suit } from '../protocol'

export type StackKey = Rank | 'joker'

export type Stack = {
  key: StackKey
  rank: Rank | null
  cards: Card[]
}

const SINGULAR: Record<Rank, string> = {
  '2': 'Two',
  '3': 'Three',
  '4': 'Four',
  '5': 'Five',
  '6': 'Six',
  '7': 'Seven',
  '8': 'Eight',
  '9': 'Nine',
  '10': 'Ten',
  J: 'Jack',
  Q: 'Queen',
  K: 'King',
  A: 'Ace',
}

const PLURAL: Record<Rank, string> = {
  '2': 'Twos',
  '3': 'Threes',
  '4': 'Fours',
  '5': 'Fives',
  '6': 'Sixes',
  '7': 'Sevens',
  '8': 'Eights',
  '9': 'Nines',
  '10': 'Tens',
  J: 'Jacks',
  Q: 'Queens',
  K: 'Kings',
  A: 'Aces',
}

const SUIT_SYMBOL: Record<Suit, string> = { S: '♠', H: '♥', D: '♦', C: '♣' }

export function rankPlural(rank: Rank): string {
  return PLURAL[rank].toUpperCase()
}

export function roundRankBadge(rank: Rank | null): string {
  return rank === null ? 'No call yet' : rankPlural(rank)
}

export function rankCount(count: number, rank: Rank): string {
  return `${count} ${count === 1 ? SINGULAR[rank] : PLURAL[rank]}`
}

export function suitSymbol(suit: Suit | null): string {
  return suit === null ? '' : SUIT_SYMBOL[suit]
}

export function cardLabel(card: Card): string {
  return card.rank === null ? 'Joker' : `${card.rank}${suitSymbol(card.suit)}`
}

export function stackLabel(stack: Stack): string {
  return `${stack.rank === null ? 'Joker' : stack.rank} ×${stack.cards.length}`
}

export function buildStacks(hand: Card[]): Stack[] {
  const stacks: Stack[] = []
  for (const rank of RANKS) {
    const cards = hand.filter((c) => c.rank === rank).sort((a, b) => a.id - b.id)
    if (cards.length > 0) stacks.push({ key: rank, rank, cards })
  }
  const jokers = hand.filter((c) => c.rank === null).sort((a, b) => a.id - b.id)
  if (jokers.length > 0) stacks.push({ key: 'joker', rank: null, cards: jokers })
  return stacks
}

export function liftFromStack(selection: number[], stack: Stack): number[] {
  const next = stack.cards.find((c) => !selection.includes(c.id))
  return next === undefined ? selection : [...selection, next.id]
}

export function dropCard(selection: number[], id: number): number[] {
  return selection.filter((s) => s !== id)
}

export function clearSelection(): number[] {
  return []
}

export function pruneSelection(selection: number[], hand: Card[]): number[] {
  const ids = new Set(hand.map((c) => c.id))
  const kept = selection.filter((id) => ids.has(id))
  return kept.length === selection.length ? selection : kept
}

export function liftedCards(selection: number[], hand: Card[]): Card[] {
  const byId = new Map(hand.map((c) => [c.id, c]))
  return selection.flatMap((id) => {
    const card = byId.get(id)
    return card === undefined ? [] : [card]
  })
}

export function orderOpponents(seats: Seat[], you: PlayerId): Seat[] {
  const index = seats.findIndex((s) => s.player_id === you)
  if (index === -1) return [...seats]
  return [...seats.slice(index + 1), ...seats.slice(0, index)]
}

export function nicknameOf(seats: Seat[], player: PlayerId): string {
  return seats.find((s) => s.player_id === player)?.nickname ?? player
}

export function claimText(entry: ClaimEntry, roundRank: Rank | null): string {
  if (entry.kind === 'pass') return 'pass'
  const count = entry.count ?? 0
  if (roundRank === null) return `${count} ${count === 1 ? 'card' : 'cards'}`
  return rankCount(count, roundRank)
}

export function claimLine(entry: ClaimEntry, seats: Seat[], roundRank: Rank | null): string {
  let line = `${nicknameOf(seats, entry.player)}: ${claimText(entry, roundRank)}`
  if (entry.call) line += ' (call)'
  if (entry.timed_out) line += ' (timed out)'
  return line
}

export function placeLabel(place: number): string {
  const mod100 = place % 100
  const mod10 = place % 10
  if (mod100 >= 11 && mod100 <= 13) return `${place}th`
  if (mod10 === 1) return `${place}st`
  if (mod10 === 2) return `${place}nd`
  if (mod10 === 3) return `${place}rd`
  return `${place}th`
}

export function cardCountText(count: number): string {
  return `${count} ${count === 1 ? 'card' : 'cards'}`
}

export function seatStateText(seat: Seat): string | null {
  if (seat.status === 'finished') return seat.place === null ? '🏁' : `🏁 ${placeLabel(seat.place)}`
  if (seat.status === 'pending') return 'Last cards!'
  if (seat.status === 'leaver') return 'left'
  return null
}

export function yourStatusText(snapshot: Snapshot): string {
  const match = snapshot.match
  const seat = match?.seats.find((s) => s.player_id === snapshot.you)
  if (match === null || seat === undefined) return 'Watching'
  const parts = [seat.nickname, cardCountText(match.hand.length)]
  const state = seatStateText(seat)
  if (state !== null) parts.push(state)
  return parts.join(' · ')
}

export type LeaveMode = 'confirm' | 'plain'

export type Actions = {
  call: boolean
  play: boolean
  pass: boolean
  challenge: boolean
  leave: LeaveMode
}

export function availableActions(snapshot: Snapshot, liftedCount: number): Actions {
  const match = snapshot.match
  const you = snapshot.you
  const seat = match?.seats.find((s) => s.player_id === you)
  const holding = seat !== undefined && seat.status !== 'finished' && seat.status !== 'leaver'
  const leave: LeaveMode = holding ? 'confirm' : 'plain'
  if (match === null || match.is_over) {
    return { call: false, play: false, pass: false, challenge: false, leave }
  }
  const yourTurn = match.turn === you
  const opening = match.pile_count === 0
  return {
    call: yourTurn && opening && match.lead === you && liftedCount > 0,
    play: yourTurn && !opening && liftedCount > 0,
    pass: yourTurn && !opening,
    challenge: match.challenge_right === you,
    leave,
  }
}

export function turnText(snapshot: Snapshot): string {
  const match = snapshot.match
  if (match === null || match.turn === null) return ''
  if (match.turn === snapshot.you) return 'Your turn'
  return `${nicknameOf(match.seats, match.turn)}'s turn`
}
