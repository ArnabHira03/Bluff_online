export type PlayerId = string

export type Rank = '2' | '3' | '4' | '5' | '6' | '7' | '8' | '9' | '10' | 'J' | 'Q' | 'K' | 'A'

export const RANKS: readonly Rank[] = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

export type Suit = 'S' | 'H' | 'D' | 'C'

export type Card = {
  id: number
  rank: Rank | null
  suit: Suit | null
}

export type Phase = 'lobby' | 'playing' | 'results'

export type TurnTimer = null | 15 | 30 | 60

export type Member = {
  player_id: PlayerId
  nickname: string
  connected: boolean
}

export type SeatStatus = 'active' | 'pending' | 'finished' | 'leaver'

export type Seat = {
  player_id: PlayerId
  nickname: string
  card_count: number
  connected: boolean
  status: SeatStatus
  place: number | null
}

export type ClaimEntry = {
  player: PlayerId
  kind: 'play' | 'pass'
  count: number | null
  call: boolean
  timed_out: boolean
}

export type Standing = {
  player_id: PlayerId
  nickname: string
  result: 'placed' | 'unplaced' | 'leaver'
  place: number | null
}

export type RevealView = {
  challenger: PlayerId
  placer: PlayerId
  cards: Card[]
  success: boolean
  pile_taker: PlayerId | null
}

export type PauseView = {
  kind: 'reveal' | 'review'
  ends_in: number
  reveal: RevealView
  reviewer: PlayerId | null
  review_cards: Card[] | null
}

export type MatchView = {
  seats: Seat[]
  lead: PlayerId | null
  turn: PlayerId | null
  challenge_right: PlayerId | null
  last_placer: PlayerId | null
  round_rank: Rank | null
  pile_count: number
  claim_log: ClaimEntry[]
  hand: Card[]
  podium_size: number
  is_over: boolean
  ranking: Standing[] | null
  turn_ends_in: number | null
  pause: PauseView | null
}

export type Snapshot = {
  code: string
  phase: Phase
  host: PlayerId | null
  settings: { turn_timer: TurnTimer }
  you: PlayerId
  members: Member[]
  match: MatchView | null
}

export type SnapshotMessage = { type: 'snapshot'; snapshot: Snapshot }

export type RevealMessage = {
  type: 'reveal'
  challenger: PlayerId
  placer: PlayerId
  cards: Card[]
  success: boolean
  pile_taker: PlayerId | null
}

export type PileReviewMessage = { type: 'pile_review'; cards: Card[] }

export type TurnToastMessage = { type: 'turn_toast' }

export type ErrorMessage = { type: 'error'; seq: number | null; message: string }

export type KickedMessage = { type: 'kicked' }

export type ServerMessage =
  | SnapshotMessage
  | RevealMessage
  | PileReviewMessage
  | TurnToastMessage
  | ErrorMessage
  | KickedMessage

export type ClientAction =
  | { type: 'kick'; player_id: PlayerId }
  | { type: 'settings'; turn_timer: TurnTimer }
  | { type: 'start' }
  | { type: 'rematch' }
  | { type: 'call_play'; card_ids: number[]; rank: Rank }
  | { type: 'play'; card_ids: number[] }
  | { type: 'pass' }
  | { type: 'challenge' }
  | { type: 'skip_review' }
  | { type: 'leave' }

export type ClientMessage = ClientAction & { seq: number }

export type JoinResponse = { code: string; token: string; player_id: PlayerId }

export type RoomInfo = { code: string; exists: boolean; joinable: boolean; player_count: number }

export type LeaderboardEntry = {
  nickname: string
  matches_played: number
  wins: number
  average_finish: number
  successful_challenges: number
  caught_bluffing: number
  bluffs_got_away: number
}

export type MatchRecordPlayer = {
  nickname: string
  seat: number
  result: 'placed' | 'unplaced' | 'leaver'
  placement: number | null
  successful_challenges: number
  caught_bluffing: number
  bluffs_got_away: number
}

export type MatchRecord = {
  id: number
  started_at: string
  ended_at: string
  player_count: number
  players: MatchRecordPlayer[]
}

export const CLOSE_INVALID = 4001
export const CLOSE_REPLACED = 4000
export const CLOSE_KICKED = 4003
export const CLOSE_NORMAL = 1000
