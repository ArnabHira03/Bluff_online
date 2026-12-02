import { useState } from 'react'
import type { JSX } from 'react'
import type { Card, ClientAction, Rank, Snapshot } from '../protocol'
import { ActionBar } from './ActionBar'
import { ClaimLog } from './ClaimLog'
import { Hand } from './Hand'
import { Countdown } from './Countdown'
import { OpponentsStrip } from './OpponentsStrip'
import { Pile } from './Pile'
import { RevealOverlay, ReviewBanner, ReviewOverlay } from './Pause'
import { TurnToast } from './TurnToast'
import { useElapsed } from './useElapsed'
import {
  availableActions,
  buildStacks,
  canSkipReview,
  clearSelection,
  countdownLimitMs,
  dropCard,
  liftFromStack,
  nicknameOf,
  pauseKey,
  pauseScreen,
  pruneSelection,
  secondsLeft,
  turnCountdownHolder,
  turnText,
  yourStatusText,
} from './logic'

const NO_MATCH = {}

const NO_CARDS: Card[] = []

export type GameScreenProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
  turnToast: number
}

export function GameScreen({ snapshot, send, turnToast }: GameScreenProps): JSX.Element {
  const match = snapshot.match
  const hand = match?.hand ?? NO_CARDS
  const [selection, setSelection] = useState<number[]>([])
  const [seenHand, setSeenHand] = useState(hand)
  const [logOpen, setLogOpen] = useState(false)
  const [seenToast, setSeenToast] = useState(turnToast)
  const [skipped, setSkipped] = useState<string | null>(null)
  const elapsed = useElapsed(match ?? NO_MATCH, match === null ? 0 : countdownLimitMs(match))
  const [toastKey, setToastKey] = useState<number | null>(
    turnToast > 0 && match !== null && match.turn === snapshot.you ? turnToast : null,
  )

  if (seenHand !== hand) {
    setSeenHand(hand)
    setSelection(pruneSelection(selection, hand))
  }
  if (seenToast !== turnToast) {
    setSeenToast(turnToast)
    setToastKey(turnToast)
  }

  const pause = match?.pause ?? null
  if (pause === null && skipped !== null) setSkipped(null)

  if (match === null) return <div data-testid="screen-game" />

  const lifted = pruneSelection(selection, hand)
  const stacks = buildStacks(hand)
  const actions = availableActions(snapshot, lifted.length)

  const callPlay = (rank: Rank) => {
    if (lifted.length === 0) return
    send({ type: 'call_play', card_ids: lifted, rank })
    setSelection(clearSelection())
  }
  const screen = pauseScreen(pause, snapshot.you)
  const pauseSeconds = pause === null ? 0 : secondsLeft(pause.ends_in, elapsed)
  const countdownFor = turnCountdownHolder(match)
  const turnSeconds = match.turn_ends_in === null ? 0 : secondsLeft(match.turn_ends_in, elapsed)
  const myTurn = match.turn === snapshot.you
  const skipReview = () => {
    if (!canSkipReview(pause, snapshot.you, skipped)) return
    setSkipped(pauseKey(pause))
    send({ type: 'skip_review' })
  }
  const play = () => {
    if (lifted.length === 0) return
    send({ type: 'play', card_ids: lifted })
    setSelection(clearSelection())
  }

  return (
    <div data-testid="screen-game" className="mx-auto flex min-h-dvh max-w-xl flex-col">
      <div className="flex h-12 items-center justify-between gap-2 border-b border-gray-300 px-2">
        <span className="text-sm">Room {snapshot.code}</span>
        <button
          type="button"
          data-testid="btn-claim-log"
          aria-expanded={logOpen}
          className="relative z-30 min-h-10 rounded border border-gray-500 px-3 text-sm"
          onClick={() => setLogOpen((o) => !o)}
        >
          {logOpen ? 'Hide claims' : `Claims (${match.claim_log.length})`}
        </button>
      </div>
      {screen === 'banner' && pause?.reviewer != null && (
        <ReviewBanner reviewer={nicknameOf(match.seats, pause.reviewer)} seconds={pauseSeconds} />
      )}
      <OpponentsStrip match={match} you={snapshot.you} countdownFor={countdownFor} turnSeconds={turnSeconds} />
      <Pile match={match} turnLine={turnText(snapshot)} />
      <div className="mt-auto flex flex-col border-t border-gray-300 pt-2">
        <div
          data-testid="my-status"
          data-turn={myTurn ? 'true' : 'false'}
          className="flex items-center justify-between gap-2 px-2 pb-2 text-sm font-semibold"
        >
          <span>{yourStatusText(snapshot)}</span>
          {myTurn && countdownFor === snapshot.you && (
            <Countdown seconds={turnSeconds} testId="turn-countdown" warn playerId={snapshot.you} />
          )}
        </div>
        <Hand
          hand={hand}
          stacks={stacks}
          selection={lifted}
          onLift={(stack) => setSelection(liftFromStack(lifted, stack))}
          onDrop={(id) => setSelection(dropCard(lifted, id))}
          onClear={() => setSelection(clearSelection())}
        />
        <ActionBar
          actions={actions}
          onCall={callPlay}
          onPlay={play}
          onPass={() => send({ type: 'pass' })}
          onChallenge={() => send({ type: 'challenge' })}
          onLeave={() => send({ type: 'leave' })}
        />
      </div>
      {logOpen && <ClaimLog match={match} onClose={() => setLogOpen(false)} />}
      {toastKey !== null && <TurnToast key={toastKey} />}
      {screen === 'reveal' && pause !== null && <RevealOverlay pause={pause} seats={match.seats} seconds={pauseSeconds} />}
      {screen === 'review' && pause?.review_cards != null && (
        <ReviewOverlay
          cards={pause.review_cards}
          seconds={pauseSeconds}
          skipped={!canSkipReview(pause, snapshot.you, skipped)}
          onSkip={skipReview}
        />
      )}
    </div>
  )
}
