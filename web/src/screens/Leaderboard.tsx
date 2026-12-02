import { useEffect, useState } from 'react'
import { loadErrorMessage, loadLeaderboardData } from './leaderboardFormat'
import { LeaderboardView, type LeaderboardState } from './LeaderboardView'

export function Leaderboard({ onBack }: { onBack: () => void }) {
  const [state, setState] = useState<LeaderboardState>({ kind: 'loading' })

  useEffect(() => {
    let active = true
    loadLeaderboardData()
      .then((data) => {
        if (active) setState({ kind: 'ready', ...data })
      })
      .catch((caught: unknown) => {
        if (active) setState({ kind: 'error', message: loadErrorMessage(caught) })
      })
    return () => {
      active = false
    }
  }, [])

  return <LeaderboardView state={state} onBack={onBack} />
}
