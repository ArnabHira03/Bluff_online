import type { ReactNode } from 'react'
import { createPortal } from 'react-dom'

export const primaryButton =
  'min-h-14 w-full rounded-[10px] bg-pip px-4 text-[19px] font-bold tracking-[0.02em] text-white shadow-[0_6px_14px_#8e152055] transition-[transform,background-color] active:translate-y-px active:bg-pip-deep disabled:bg-faint disabled:shadow-none'

export const secondaryButton =
  'min-h-[52px] w-full rounded-[10px] bg-stock px-3 text-[17px] font-bold text-ink shadow-press transition-transform active:translate-y-px'

export const dangerButton =
  'min-h-[52px] w-full rounded-[10px] bg-stock px-3 text-[17px] font-bold text-pip shadow-[0_0_0_2px_var(--color-pip),0_2px_6px_#c8202f2e] transition-transform active:translate-y-px'

export const quietButton =
  'min-h-11 rounded-lg px-3 text-[15px] font-semibold text-ink shadow-[0_0_0_1.5px_var(--color-ink)] transition-transform active:translate-y-px'

type Props = {
  title: string
  children: ReactNode
  onCancel: () => void
}

export function Sheet({ title, children, onCancel }: Props) {
  return createPortal(
    <div className="bluff-table fixed inset-0 z-40 flex items-end justify-center bg-ink/60 p-3 font-sans text-ink">
      <div
        role="dialog"
        aria-label={title}
        className="relative flex w-full max-w-md flex-col gap-4 rounded-2xl bg-stock p-5 pb-4 shadow-sheet"
      >
        <span className="pointer-events-none absolute inset-2 rounded-[11px] border-2 border-navy" aria-hidden="true" />
        <div className="relative pt-1 text-[18px] font-semibold text-balance">{title}</div>
        <div className="relative flex flex-col gap-3">{children}</div>
        <button type="button" className="relative min-h-11 text-[15px] font-semibold text-mute" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>,
    document.body,
  )
}
