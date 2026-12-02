import { useEffect, useState } from 'react'

export function TurnToast() {
  const [stage, setStage] = useState<'shown' | 'fading' | 'hidden'>('shown')

  useEffect(() => {
    const fade = setTimeout(() => setStage('fading'), 5000)
    const hide = setTimeout(() => setStage('hidden'), 6000)
    return () => {
      clearTimeout(fade)
      clearTimeout(hide)
    }
  }, [])

  if (stage === 'hidden') return null
  return (
    <div
      data-testid="turn-toast"
      role="status"
      className={`pointer-events-none fixed top-14 left-1/2 z-50 -translate-x-1/2 rounded bg-gray-900 px-4 py-2 text-white transition-opacity duration-1000 ${
        stage === 'fading' ? 'opacity-0' : 'opacity-100'
      }`}
    >
      Your turn now
    </div>
  )
}
