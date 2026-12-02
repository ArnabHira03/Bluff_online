import type { Card, Rank } from '../protocol'
import { CardFace, JokerStar } from './CardFace'
import type { Stack } from './logic'
import { isRedSuit, liftedCards, suitSymbol } from './logic'
import { quietButton } from './Sheet'

type Props = {
  hand: Card[]
  stacks: Stack[]
  selection: number[]
  roundRank: Rank | null
  onLift: (stack: Stack) => void
  onDrop: (id: number) => void
  onClear: () => void
}

function depth(count: number): string {
  if (count >= 3) {
    return 'shadow-[0_0_0_1px_var(--color-edge),2px_-3px_0_-1px_#fff,2px_-3px_0_0_#16161a40,4px_-6px_0_-1px_#fff,4px_-6px_0_0_#16161a30]'
  }
  if (count === 2) return 'shadow-[0_0_0_1px_var(--color-edge),2px_-3px_0_-1px_#fff,2px_-3px_0_0_#16161a40]'
  return 'shadow-card'
}

export function Hand({ hand, stacks, selection, roundRank, onLift, onDrop, onClear }: Props) {
  const lifted = liftedCards(selection, hand)
  return (
    <div className="flex flex-col gap-4">
      <div className={`flex items-center gap-2 ${lifted.length === 0 ? 'min-h-12' : 'min-h-[88px]'} rounded-lg bg-[repeating-linear-gradient(45deg,#23356b0f_0_1px,transparent_1px_8px)] px-2`}>
        {lifted.length === 0 && <span className="flex-1 px-1 text-[14px] text-mute">Tap a stack to lift cards</span>}
        <div className={`min-w-0 flex-1 gap-1.5 overflow-x-auto py-2 ${lifted.length === 0 ? 'hidden' : 'flex'}`}>
          {lifted.map((card) => (
            <button
              key={card.id}
              type="button"
              data-testid="lifted-card"
              data-card-id={card.id}
              className="shrink-0 -translate-y-1 rounded-[7px] shadow-lift transition-transform active:translate-y-0"
              onClick={() => onDrop(card.id)}
            >
              <CardFace card={card} />
            </button>
          ))}
        </div>
        {lifted.length > 0 && (
          <button type="button" data-testid="btn-clear" className={`${quietButton} shrink-0 bg-stock`} onClick={onClear}>
            Clear
          </button>
        )}
      </div>
      <div className="grid grid-cols-8 gap-x-[5px] gap-y-3">
        {stacks.length === 0 && <span className="col-span-8 text-[14px] text-mute">No cards in hand</span>}
        {stacks.map((stack) => {
          const remaining = stack.cards.filter((c) => !selection.includes(c.id))
          const matches = stack.rank !== null && stack.rank === roundRank
          const empty = remaining.length === 0
          return (
            <button
              key={stack.key}
              type="button"
              data-testid="hand-stack"
              data-rank={stack.key}
              aria-label={`${stack.rank === null ? 'Joker' : stack.rank} ×${remaining.length}`}
              aria-disabled={empty}
              className={`relative h-[72px] min-w-0 rounded-md bg-face text-left transition-[opacity,transform] active:-translate-y-0.5 ${depth(
                remaining.length,
              )} ${empty ? 'opacity-35' : ''}`}
              onClick={() => onLift(stack)}
            >
              <span className="absolute top-1 left-1.5 flex flex-col leading-none">
                {stack.rank === null ? (
                  <JokerStar className="size-5 text-pip" />
                ) : (
                  <span className="index text-[19px]">{stack.rank}</span>
                )}
                <span className="mt-0.5 flex flex-wrap text-[11px] leading-[12px]">
                  {stack.rank !== null &&
                    remaining.slice(0, 4).map((c) => (
                      <span key={c.id} className={isRedSuit(c.suit) ? 'text-pip' : 'text-ink'}>
                        {suitSymbol(c.suit)}
                      </span>
                    ))}
                </span>
              </span>
              <span
                className={`absolute inset-x-0 bottom-0 h-[22px] rounded-b-md text-center text-[13px] leading-[22px] font-bold text-white ${
                  matches ? 'bg-navy' : 'bg-ink'
                }`}
              >
                ×{remaining.length}
              </span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
