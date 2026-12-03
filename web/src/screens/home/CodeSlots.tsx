import { useId, useState } from 'react'

type Props = {
  value: string
  onChange: (value: string) => void
}

const SLOTS = [0, 1, 2, 3]

export function CodeSlots({ value, onChange }: Props) {
  const id = useId()
  const [focused, setFocused] = useState(false)
  const [dealt] = useState(() => value.length === SLOTS.length)
  const active = focused ? Math.min(value.length, SLOTS.length - 1) : -1

  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-[15px] font-semibold">
        Room code
      </label>
      <div className="relative">
        <div className="grid grid-cols-4 gap-2.5" aria-hidden="true">
          {SLOTS.map((slot) => {
            const letter = value[slot] ?? ''
            const isActive = slot === active
            const ring = isActive
              ? 'shadow-[0_0_0_2px_var(--color-navy),0_2px_4px_#16161a1f]'
              : letter
                ? 'shadow-card'
                : 'border-2 border-dashed border-navy/35'
            return (
              <span
                key={slot}
                className={`relative flex aspect-[5/7] items-center justify-center rounded-[7px] bg-face transition-shadow ${ring} ${dealt ? 'animate-drop' : ''}`}
                style={dealt ? { animationDelay: `${slot * 70}ms` } : undefined}
              >
                {letter ? (
                  <>
                    <span className="index absolute top-1.5 left-2 text-[15px] leading-none text-navy">{letter}</span>
                    <span className="index text-[48px] leading-none text-navy">{letter}</span>
                  </>
                ) : (
                  isActive && <span className="h-10 w-[3px] rounded-full bg-navy motion-safe:animate-pulse" />
                )}
              </span>
            )
          })}
        </div>
        <input
          id={id}
          data-testid="input-code"
          className="absolute inset-0 h-full w-full cursor-text appearance-none rounded-[7px] bg-transparent text-base text-transparent uppercase caret-transparent selection:bg-transparent"
          value={value}
          maxLength={4}
          autoCapitalize="characters"
          autoComplete="off"
          autoCorrect="off"
          spellCheck={false}
          enterKeyHint="go"
          onFocus={() => setFocused(true)}
          onBlur={() => setFocused(false)}
          onChange={(event) => onChange(event.target.value.toUpperCase())}
        />
      </div>
    </div>
  )
}
