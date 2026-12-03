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
    <div className="pointer-events-none absolute inset-x-0 -top-14 z-20 flex justify-center">
      <div
        data-testid="turn-toast"
        role="status"
        className={`animate-drop flex h-11 items-center rounded-lg bg-pip px-5 font-sans text-[16px] font-bold tracking-[0.04em] text-white uppercase shadow-[0_10px_24px_#8e152066] transition-opacity duration-1000 ${
          stage === 'fading' ? 'opacity-0' : 'opacity-100'
        }`}
      >
        Your turn now
      </div>
    </div>
  )
}
