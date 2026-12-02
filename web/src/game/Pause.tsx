import type { Card, PauseView, Seat } from '../protocol'
import { CardBack, CardFace } from './CardFace'
import { Countdown } from './Countdown'
import { challengeText, reviewingText, takerText, verdictText } from './logic'

const TILTS = ['-rotate-[7deg]', 'rotate-[7deg]', '-rotate-[4deg]', 'rotate-[4deg]']

function Flip({ card, testId, size, delay, tilt }: { card: Card; testId: string; size: 'md' | 'lg'; delay: number; tilt: string }) {
  const box = size === 'lg' ? 'h-[190px] w-[136px]' : 'h-[104px] w-[74px]'
  return (
    <span data-testid={testId} data-card-id={card.id} className={`relative block ${box} ${tilt} [perspective:700px]`}>
      <span
        className="animate-flip relative block size-full [transform-style:preserve-3d]"
        style={{ animationDelay: `${delay}ms` }}
      >
        <span className="absolute inset-0 rounded-[12px] shadow-lift [backface-visibility:hidden]">
          <CardFace card={card} size={size} />
        </span>
        <CardBack className="absolute inset-0 [backface-visibility:hidden] [transform:rotateY(180deg)]" />
      </span>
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
  const big = reveal.cards.length <= 2
  return (
    <div className="bluff-table fixed inset-0 z-30 flex items-start justify-center overflow-y-auto bg-ink/80 px-4 pt-[10dvh] pb-6 font-sans text-ink">
      <div
        data-testid="reveal"
        data-success={reveal.success ? 'true' : 'false'}
        role="status"
        className="relative flex w-full max-w-sm flex-col items-center gap-5 rounded-2xl bg-stock px-5 pt-7 pb-6 text-center shadow-sheet"
      >
        <span className="pointer-events-none absolute inset-2.5 rounded-[10px] border-2 border-navy" aria-hidden="true" />
        <span
          data-testid="reveal-verdict"
          className={`index relative text-[52px] leading-none text-balance ${reveal.success ? 'text-pip' : 'text-ink'}`}
        >
          {verdictText(reveal)}
        </span>
        <div className={`relative flex flex-wrap justify-center py-2 ${big ? 'gap-5' : 'gap-3'}`}>
          {reveal.cards.map((card, i) => (
            <Flip
              key={card.id}
              card={card}
              testId="reveal-card"
              size={big ? 'lg' : 'md'}
              delay={250 + i * 140}
              tilt={reveal.cards.length === 1 ? '' : TILTS[i % TILTS.length]}
            />
          ))}
        </div>
        <div className="relative flex flex-col items-center gap-1">
          <span data-testid="reveal-taker" className="index text-[24px] leading-tight">
            {takerText(reveal, seats)}
          </span>
          <span className="text-[16px] font-semibold text-mute">{challengeText(reveal, seats)}</span>
        </div>
        <span className="relative inline-flex h-11 min-w-16 items-center justify-center rounded-lg bg-navy px-3 text-[22px] text-white">
          <Countdown seconds={seconds} testId="pause-countdown" />
        </span>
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
      className="bluff-table ground fixed inset-0 z-50 flex flex-col gap-4 overflow-y-auto p-4 font-sans text-ink"
      onClick={onSkip}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') onSkip()
      }}
    >
      <div className="flex items-center justify-between gap-2 pt-2">
        <span className="index text-[30px] leading-none">Your pile review</span>
        <span className="inline-flex h-11 min-w-16 items-center justify-center rounded-lg bg-navy px-3 text-[22px] text-white">
          <Countdown seconds={seconds} testId="pause-countdown" />
        </span>
      </div>
      <div className="text-[15px] text-mute">
        {cards.length} {cards.length === 1 ? 'card' : 'cards'} in the order played
      </div>
      <div className="flex flex-wrap gap-2">
        {cards.map((card) => (
          <span key={card.id} data-testid="review-card" data-card-id={card.id} className="rounded-[7px] shadow-card">
            <CardFace card={card} />
          </span>
        ))}
      </div>
      <div className="mt-auto pt-2 text-center text-[15px] font-medium text-mute">{skipped ? 'Skipping…' : 'Tap anywhere to skip'}</div>
    </div>
  )
}

type BannerProps = {
  reviewer: string
  seconds: number
}

export function ReviewBanner({ reviewer, seconds }: BannerProps) {
  return (
    <div
      data-testid="review-banner"
      role="status"
      className="mx-3 mt-1 flex min-h-10 items-center justify-between gap-2 rounded-lg bg-navy px-3 text-[14px] font-medium text-stock"
    >
      <span>{reviewingText(reviewer)}</span>
      <Countdown seconds={seconds} testId="pause-countdown" className="text-[17px]" />
    </div>
  )
}
