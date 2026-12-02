import type { Card, PauseView, Seat } from '../protocol'
import { Countdown } from './Countdown'
import { cardLabel, challengeText, reviewingText, takerText, verdictText } from './logic'

function FaceUp({ card, testId }: { card: Card; testId: string }) {
  return (
    <span
      data-testid={testId}
      data-card-id={card.id}
      className="inline-flex min-w-11 items-center justify-center rounded border-2 border-gray-800 bg-white px-2 py-2 font-bold"
    >
      {cardLabel(card)}
    </span>
  )
}

type RevealProps = {
  pause: PauseView
  seats: Seat[]
  seconds: number
}

export function RevealOverlay({ pause, seats, seconds }: RevealProps) {
  const reveal = pause.reveal
  return (
    <div className="pointer-events-none fixed inset-x-0 top-12 z-30 flex justify-center px-2 pt-2">
      <div
        data-testid="reveal"
        data-success={reveal.success ? 'true' : 'false'}
        role="status"
        className="pointer-events-auto flex max-h-[60dvh] w-full max-w-md flex-col gap-2 overflow-y-auto rounded border-2 border-gray-800 bg-white p-3 shadow-lg"
      >
        <div className="flex items-center justify-between gap-2">
          <span
            data-testid="reveal-verdict"
            className={`text-2xl font-bold ${reveal.success ? 'text-red-700' : 'text-green-700'}`}
          >
            {verdictText(reveal)}
          </span>
          <Countdown seconds={seconds} testId="pause-countdown" />
        </div>
        <div className="text-sm">{challengeText(reveal, seats)}</div>
        <div className="flex flex-wrap gap-1">
          {reveal.cards.map((card) => (
            <FaceUp key={card.id} card={card} testId="reveal-card" />
          ))}
        </div>
        <div data-testid="reveal-taker" className="font-semibold">
          {takerText(reveal, seats)}
        </div>
      </div>
    </div>
  )
}

type ReviewProps = {
  cards: Card[]
  seconds: number
  skipped: boolean
  onSkip: () => void
}

export function ReviewOverlay({ cards, seconds, skipped, onSkip }: ReviewProps) {
  return (
    <div
      data-testid="pile-review"
      role="button"
      tabIndex={0}
      aria-label="Your pile review, tap to skip"
      className="fixed inset-0 z-50 flex flex-col gap-3 overflow-y-auto bg-white p-3"
      onClick={onSkip}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') onSkip()
      }}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-xl font-bold">Your pile review</span>
        <Countdown seconds={seconds} testId="pause-countdown" />
      </div>
      <div className="text-sm text-gray-600">
        {cards.length} {cards.length === 1 ? 'card' : 'cards'} in the order played
      </div>
      <div className="flex flex-wrap gap-1">
        {cards.map((card) => (
          <FaceUp key={card.id} card={card} testId="review-card" />
        ))}
      </div>
      <div className="mt-auto pt-2 text-center text-sm text-gray-600">{skipped ? 'Skipping…' : 'Tap anywhere to skip'}</div>
    </div>
  )
}

type BannerProps = {
  reviewer: string
  seconds: number
}

export function ReviewBanner({ reviewer, seconds }: BannerProps) {
  return (
    <div data-testid="review-banner" role="status" className="border-b border-gray-300 bg-yellow-100 px-2 py-2 text-sm">
      {reviewingText(reviewer)} · <Countdown seconds={seconds} testId="pause-countdown" />
    </div>
  )
}
