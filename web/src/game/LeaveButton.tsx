import { useState } from 'react'
import type { LeaveMode } from './logic'
import { Sheet, secondaryButton } from './Sheet'

type Props = {
  mode: LeaveMode
  onLeave: () => void
}

export function LeaveButton({ mode, onLeave }: Props) {
  const [confirming, setConfirming] = useState(false)
  return (
    <>
      <button
        type="button"
        data-testid="btn-leave"
        className="-ml-1 flex min-h-11 shrink-0 items-center gap-0.5 rounded-lg pr-2 pl-1 text-[15px] font-medium text-mute active:text-ink"
        onClick={() => (mode === 'confirm' ? setConfirming(true) : onLeave())}
      >
        <svg viewBox="0 0 16 16" aria-hidden="true" className="size-4">
          <path d="M10 3.5L5.5 8l4.5 4.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" fill="none" />
        </svg>
        Leave
      </button>
      {confirming && (
        <Sheet title="Are you sure? Your cards will be set aside" onCancel={() => setConfirming(false)}>
          <button
            type="button"
            data-testid="btn-confirm-leave"
            className={secondaryButton}
            onClick={() => {
              onLeave()
              setConfirming(false)
            }}
          >
            Leave
          </button>
        </Sheet>
      )}
    </>
  )
}
