import { useState } from 'react'
import type { JSX } from 'react'
import type { Card, ClientAction, Rank, Snapshot } from '../protocol'
import { ActionBar } from './ActionBar'
import { ClaimLog } from './ClaimLog'
import { Hand } from './Hand'
import { Countdown } from './Countdown'
import { LeaveButton } from './LeaveButton'
import { OpponentsStrip } from './OpponentsStrip'
import { Pile } from './Pile'
import { RevealOverlay, ReviewBanner, ReviewOverlay } from './Pause'
import { quietButton } from './Sheet'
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
    <div data-testid="screen-game" className="bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col font-sans text-ink">
      <div className={`relative z-[35] flex h-14 items-center gap-2 px-3 transition-opacity ${screen === 'reveal' ? 'opacity-30' : ''}`}>
        <LeaveButton mode={actions.leave} onLeave={() => send({ type: 'leave' })} />
        <span className="flex min-w-0 flex-1 items-baseline gap-1.5">
          <span className="text-[13px] font-medium text-mute">Room</span>
          <span className="index truncate text-[20px]">{snapshot.code}</span>
        </span>
        <button
          type="button"
          data-testid="btn-claim-log"
          aria-expanded={logOpen}
          className={`${quietButton} shrink-0 ${logOpen ? 'bg-ink text-stock' : 'bg-stock'}`}
          onClick={() => setLogOpen((o) => !o)}
        >
          {logOpen ? 'Hide claims' : `Claims (${match.claim_log.length})`}
        </button>
      </div>
      {screen === 'banner' && pause?.reviewer != null && (
        <ReviewBanner reviewer={nicknameOf(match.seats, pause.reviewer)} seconds={pauseSeconds} />
      )}
      <OpponentsStrip match={match} you={snapshot.you} countdownFor={countdownFor} turnSeconds={turnSeconds} />
      <div className="flex flex-1 flex-col justify-center">
        <Pile match={match} compact={match.seats.length > 7} />
      </div>
      <div className="sticky bottom-0 z-10 px-3 pt-2 pb-[max(12px,env(safe-area-inset-bottom))]">
        <div
          className={`flex flex-col gap-3 rounded-2xl bg-stock p-3 pt-3.5 ${
            myTurn
              ? 'shadow-[0_0_0_2px_var(--color-pip),0_4px_14px_#16161a24]'
              : 'shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]'
          }`}
        >
          <div
            data-testid="my-status"
            data-turn={myTurn ? 'true' : 'false'}
            className="flex min-h-8 items-center justify-between gap-2"
          >
            <span className="min-w-0 truncate text-[16px] font-semibold">{yourStatusText(snapshot)}</span>
            <span className="flex shrink-0 gap-1.5">
              {match.challenge_right === snapshot.you && <span className="tab h-[30px] rounded-md bg-navy px-2.5 text-[13px]">can challenge</span>}
              {myTurn && (
                <span className="tab h-[30px] gap-2 rounded-md bg-pip pr-1.5 pl-2.5 text-[13px]">
                  {turnText(snapshot)}
                  {countdownFor === snapshot.you && (
                    <span className="rounded-[4px] bg-face px-1.5 text-[17px] leading-[22px] tracking-normal text-ink normal-case">
                      <Countdown seconds={turnSeconds} testId="turn-countdown" warn playerId={snapshot.you} />
                    </span>
                  )}
                </span>
              )}
            </span>
          </div>
          <Hand
            hand={hand}
            stacks={stacks}
            selection={lifted}
            roundRank={match.round_rank}
            onLift={(stack) => setSelection(liftFromStack(lifted, stack))}
            onDrop={(id) => setSelection(dropCard(lifted, id))}
            onClear={() => setSelection(clearSelection())}
          />
          {toastKey !== null && <TurnToast key={toastKey} />}
          <ActionBar
            actions={actions}
            onCall={callPlay}
            onPlay={play}
            onPass={() => send({ type: 'pass' })}
            onChallenge={() => send({ type: 'challenge' })}
          />
        </div>
      </div>
      {logOpen && <ClaimLog match={match} onClose={() => setLogOpen(false)} />}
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
