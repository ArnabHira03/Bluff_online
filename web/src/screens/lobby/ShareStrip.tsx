import { useEffect, useState } from 'react'
import { copyText } from '../../components/copy'
import { quietButton } from '../../game/Sheet'

type Props = {
  link: string
}

export function ShareStrip({ link }: Props) {
  const [copied, setCopied] = useState<string | null>(null)

  useEffect(() => {
    if (copied === null) return
    const id = window.setTimeout(() => setCopied(null), 2500)
    return () => window.clearTimeout(id)
  }, [copied])

  const onCopy = async () => {
    const ok = await copyText(link)
    setCopied(ok ? 'Copied' : 'Copy failed')
  }

  return (
    <div className="flex items-center gap-2 rounded-lg bg-stock py-1 pr-1 pl-3 shadow-card">
      <a
        data-testid="share-link"
        href={link}
        className="flex min-h-11 min-w-0 flex-1 items-center text-[14px] font-medium text-mute underline decoration-edge underline-offset-4"
      >
        <span className="truncate">{link}</span>
      </a>
      <button
        type="button"
        className={`${quietButton} min-w-[104px] shrink-0 ${copied === 'Copied' ? 'bg-ink text-stock' : 'bg-stock'}`}
        onClick={() => void onCopy()}
      >
        <span aria-live="polite">{copied ?? 'Copy link'}</span>
      </button>
    </div>
  )
}
