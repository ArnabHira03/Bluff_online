import type { ReactNode } from 'react'

export const panelSurface = 'rounded-2xl bg-stock shadow-[0_0_0_1px_var(--color-edge),0_4px_14px_#16161a24]'

type Props = {
  title: string
  id: string
  aside?: ReactNode
  children: ReactNode
}

export function Panel({ title, id, aside, children }: Props) {
  return (
    <section aria-labelledby={id} className={`${panelSurface} px-3 pt-3 pb-1`}>
      <div className="flex items-baseline justify-between gap-2 border-b-2 border-ink pb-1.5">
        <h2 id={id} className="text-[20px] leading-none font-bold">
          {title}
        </h2>
        {aside}
      </div>
      {children}
    </section>
  )
}
