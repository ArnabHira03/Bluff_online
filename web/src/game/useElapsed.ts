import { useEffect, useState } from 'react'

export function useElapsed(source: object, limitMs: number): number {
  const [state, setState] = useState({ source, elapsed: 0 })
  let current = state
  if (state.source !== source) {
    current = { source, elapsed: 0 }
    setState(current)
  }

  useEffect(() => {
    if (limitMs <= 0) return
    const startedAt = performance.now()
    const id = setInterval(() => {
      const elapsed = performance.now() - startedAt
      setState({ source, elapsed })
      if (elapsed >= limitMs) clearInterval(id)
    }, 250)
    return () => clearInterval(id)
  }, [source, limitMs])

  return current.elapsed
}
