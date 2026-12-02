import { useState } from 'react'
import type { JSX } from 'react'
import type { Card, ClientAction, Rank, Snapshot } from '../protocol'
import { ActionBar } from './ActionBar'
import { ClaimLog } from './ClaimLog'
import { Hand } from './Hand'
import { OpponentsStrip } from './OpponentsStrip'
import { Pile } from './Pile'
import { TurnToast } from './TurnToast'
import {
  availableActions,
  buildStacks,
  clearSelection,
  dropCard,
  liftFromStack,
  pruneSelection,
  turnText,
  yourStatusText,
} from './logic'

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

  if (match === null) return <div data-testid="screen-game" />

  const lifted = pruneSelection(selection, hand)
  const stacks = buildStacks(hand)
  const actions = availableActions(snapshot, lifted.length)

  const callPlay = (rank: Rank) => {
    if (lifted.length === 0) return
    send({ type: 'call_play', card_ids: lifted, rank })
    setSelection(clearSelection())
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
      <OpponentsStrip match={match} you={snapshot.you} />
      <Pile match={match} turnLine={turnText(snapshot)} />
      <div className="mt-auto flex flex-col border-t border-gray-300 pt-2">
        <div className="px-2 pb-2 text-sm font-semibold">{yourStatusText(snapshot)}</div>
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
    </div>
  )
}
