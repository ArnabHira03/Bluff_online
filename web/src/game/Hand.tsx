import type { Card } from '../protocol'
import type { Stack } from './logic'
import { cardLabel, liftedCards, stackLabel, suitSymbol } from './logic'

type Props = {
  hand: Card[]
  stacks: Stack[]
  selection: number[]
  onLift: (stack: Stack) => void
  onDrop: (id: number) => void
  onClear: () => void
}

export function Hand({ hand, stacks, selection, onLift, onDrop, onClear }: Props) {
  const lifted = liftedCards(selection, hand)
  return (
    <div className="flex flex-col gap-2 px-2">
      <div className="flex min-h-11 flex-wrap items-center gap-1">
        {lifted.length === 0 && <span className="text-sm text-gray-600">Tap a stack to lift cards</span>}
        {lifted.map((card) => (
          <button
            key={card.id}
            type="button"
            data-testid="lifted-card"
            data-card-id={card.id}
            className="rounded border-2 border-blue-600 bg-blue-50 px-2 py-2 text-sm"
            onClick={() => onDrop(card.id)}
          >
            {cardLabel(card)}
          </button>
        ))}
        {lifted.length > 0 && (
          <button
            type="button"
            data-testid="btn-clear"
            className="ml-auto rounded border border-gray-500 px-3 py-2 text-sm"
            onClick={onClear}
          >
            Clear
          </button>
        )}
      </div>
      <div className="flex flex-wrap gap-1">
        {stacks.length === 0 && <span className="text-sm text-gray-600">No cards in hand</span>}
        {stacks.map((stack) => {
          const remaining = stack.cards.filter((c) => !selection.includes(c.id))
          return (
            <button
              key={stack.key}
              type="button"
              data-testid="hand-stack"
              data-rank={stack.key}
              className={`flex w-16 flex-col items-center rounded border border-gray-700 px-1 py-1 text-sm ${
                remaining.length === 0 ? 'opacity-40' : ''
              }`}
              onClick={() => onLift(stack)}
            >
              <span className="font-bold">{stackLabel(stack)}</span>
              <span className="text-xs break-all">
                {stack.rank === null ? '🃏'.repeat(remaining.length) : remaining.map((c) => suitSymbol(c.suit)).join('')}
              </span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
