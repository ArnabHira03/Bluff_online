import { useRef } from 'react'
import type { KeyboardEvent } from 'react'
import type { TurnTimer } from '../../protocol'
import { TIMER_OPTIONS, timerLabel, timerToValue } from '../format'
import { nextTimerIndex } from './pad'

type Props = {
  value: TurnTimer
  onChange: (timer: TurnTimer) => void
}

export function TimerChips({ value, onChange }: Props) {
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const selected = Math.max(0, TIMER_OPTIONS.indexOf(value))

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    const next = nextTimerIndex(selected, event.key, TIMER_OPTIONS.length)
    if (next === null) return
    event.preventDefault()
    refs.current[next]?.focus()
    if (next !== selected) onChange(TIMER_OPTIONS[next])
  }

  return (
    <div
      role="radiogroup"
      aria-label="Turn timer"
      data-testid="select-timer"
      data-value={timerToValue(value)}
      className="grid grid-cols-4 gap-2"
      onKeyDown={onKeyDown}
    >
      {TIMER_OPTIONS.map((option, index) => {
        const checked = index === selected
        return (
          <button
            key={timerToValue(option)}
            ref={(el) => {
              refs.current[index] = el
            }}
            type="button"
            role="radio"
            aria-checked={checked}
            tabIndex={checked ? 0 : -1}
            data-testid="timer-option"
            data-value={timerToValue(option)}
            className={`min-h-11 rounded-lg ${option === null ? 'text-[16px] font-bold' : 'index text-[19px]'} transition-[transform,background-color,color] active:translate-y-px ${
              checked ? 'bg-ink text-stock shadow-[0_0_0_1.5px_var(--color-ink),0_2px_4px_#16161a33]' : 'bg-stock text-ink shadow-[0_0_0_1.5px_var(--color-ink)]'
            }`}
            onClick={() => {
              if (!checked) onChange(option)
            }}
          >
            {timerLabel(option)}
          </button>
        )
      })}
    </div>
  )
}
