import type { Card } from '../protocol'
import { cardLabel, isRedSuit, suitSymbol } from './logic'

export function JokerCap({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 64 64" aria-hidden="true" className={className}>
      <g stroke="var(--color-ink)" strokeWidth="2.4" strokeLinejoin="round" strokeLinecap="round">
        <path fill="var(--color-pip)" d="M24 46 C19 35 11 28 4.5 25.5 C7.5 32 9.5 39 11.5 47 Z" />
        <path fill="var(--color-pip)" d="M40 46 C45 35 53 28 59.5 25.5 C56.5 32 54.5 39 52.5 47 Z" />
        <path fill="var(--color-ink)" d="M19 46 C18.5 30 24.5 16 32 8 C39.5 16 45.5 30 45 46 Z" />
        <rect x="9" y="44" width="46" height="10" rx="3.5" fill="var(--color-face)" />
        <circle cx="4.5" cy="25.5" r="3.8" fill="var(--color-face)" />
        <circle cx="59.5" cy="25.5" r="3.8" fill="var(--color-face)" />
        <circle cx="32" cy="8" r="3.8" fill="var(--color-face)" />
      </g>
      <g fill="var(--color-pip)">
        <path d="M19 45.8 l3 3.2 l-3 3.2 l-3 -3.2 z" />
        <path d="M32 45.8 l3 3.2 l-3 3.2 l-3 -3.2 z" />
        <path d="M45 45.8 l3 3.2 l-3 3.2 l-3 -3.2 z" />
      </g>
      <g stroke="var(--color-ink)" strokeWidth="1.4" strokeLinecap="round">
        <path d="M3 27.2 h3" />
        <path d="M58 27.2 h3" />
        <path d="M30.5 9.7 h3" />
      </g>
    </svg>
  )
}

export function JokerIndex({ className = '' }: { className?: string }) {
  return (
    <span className={`index flex flex-col items-center leading-[0.9] text-pip ${className}`}>
      {'JOKER'.split('').map((letter, i) => (
        <span key={i}>{letter}</span>
      ))}
    </span>
  )
}

type Size = 'sm' | 'md' | 'lg'

const SIZES: Record<Size, { box: string; corner: string; suit: string; pip: string; joker: string; word: string }> = {
  sm: { box: 'h-[76px] w-[54px] rounded-[7px]', corner: 'text-[20px]', suit: 'text-[15px]', pip: 'text-[28px]', joker: 'size-[34px]', word: 'text-[10.5px]' },
  md: { box: 'h-[104px] w-[74px] rounded-[9px]', corner: 'text-[24px]', suit: 'text-[18px]', pip: 'text-[40px]', joker: 'size-12', word: 'text-[12.5px]' },
  lg: { box: 'h-[190px] w-[136px] rounded-[12px]', corner: 'text-[32px]', suit: 'text-[22px]', pip: 'text-[76px]', joker: 'size-[86px]', word: 'text-[16px]' },
}

export function CardFace({ card, size = 'sm' }: { card: Card; size?: Size }) {
  const s = SIZES[size]
  const tone = card.rank === null || isRedSuit(card.suit) ? 'text-pip' : 'text-ink'
  return (
    <span className={`relative block bg-face ${s.box} ${tone}`} aria-label={cardLabel(card)} role="img">
      <span className={`absolute flex flex-col items-center leading-none ${size === 'lg' ? 'top-2 left-2.5' : 'top-1 left-1.5'}`} aria-hidden="true">
        {card.rank === null ? (
          <JokerIndex className={s.word} />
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
            <JokerIndex className={s.word} />
          ) : (
            <>
              <span className={`index ${s.corner}`}>{card.rank}</span>
              <span className={s.suit}>{suitSymbol(card.suit)}</span>
            </>
          )}
        </span>
      )}
      <span className={`absolute inset-0 grid place-items-center leading-none ${size === 'lg' ? (card.rank === null ? 'pl-1.5' : '') : 'pt-3 pl-3'}`} aria-hidden="true">
        {card.rank === null ? <JokerCap className={s.joker} /> : <span className={s.pip}>{suitSymbol(card.suit)}</span>}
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
