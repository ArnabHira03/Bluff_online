import type { Card } from '../protocol'
import { cardLabel, isRedSuit, suitSymbol } from './logic'

export function JokerStar({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={className}>
      <path
        fill="currentColor"
        d="M12 1.8l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.7-6.2 3.7 1.6-7L2 9l7.1-.6z"
      />
    </svg>
  )
}

type Size = 'sm' | 'md' | 'lg'

const SIZES: Record<Size, { box: string; corner: string; suit: string; pip: string; joker: string }> = {
  sm: { box: 'h-[76px] w-[54px] rounded-[7px]', corner: 'text-[20px]', suit: 'text-[15px]', pip: 'text-[28px]', joker: 'size-7' },
  md: { box: 'h-[104px] w-[74px] rounded-[9px]', corner: 'text-[24px]', suit: 'text-[18px]', pip: 'text-[40px]', joker: 'size-10' },
  lg: { box: 'h-[190px] w-[136px] rounded-[12px]', corner: 'text-[32px]', suit: 'text-[22px]', pip: 'text-[76px]', joker: 'size-20' },
}

export function CardFace({ card, size = 'sm' }: { card: Card; size?: Size }) {
  const s = SIZES[size]
  const tone = card.rank === null || isRedSuit(card.suit) ? 'text-pip' : 'text-ink'
  return (
    <span className={`relative block bg-face ${s.box} ${tone}`} aria-label={cardLabel(card)} role="img">
      <span className={`absolute flex flex-col items-center leading-none ${size === 'lg' ? 'top-2 left-2.5' : 'top-1 left-1.5'}`} aria-hidden="true">
        {card.rank === null ? (
          <JokerStar className={size === 'lg' ? 'size-5' : 'size-4'} />
        ) : (
          <>
            <span className={`index ${s.corner}`}>{card.rank}</span>
            <span className={s.suit}>{suitSymbol(card.suit)}</span>
          </>
        )}
      </span>
      {size === 'lg' && (
        <span className="absolute right-2.5 bottom-2 flex rotate-180 flex-col items-center leading-none" aria-hidden="true">
          {card.rank === null ? (
            <JokerStar className="size-5" />
          ) : (
            <>
              <span className={`index ${s.corner}`}>{card.rank}</span>
              <span className={s.suit}>{suitSymbol(card.suit)}</span>
            </>
          )}
        </span>
      )}
      <span className={`absolute inset-0 grid place-items-center leading-none ${size === 'lg' ? '' : 'pt-3 pl-3'}`} aria-hidden="true">
        {card.rank === null ? <JokerStar className={s.joker} /> : <span className={s.pip}>{suitSymbol(card.suit)}</span>}
      </span>
    </span>
  )
}

export function CardBack({ className = '' }: { className?: string }) {
  return (
    <span className={`block rounded-[9px] bg-stock p-1.5 shadow-card ${className}`} aria-hidden="true">
      <span className="back-pattern block h-full rounded-[5px] border-2 border-navy" />
    </span>
  )
}
