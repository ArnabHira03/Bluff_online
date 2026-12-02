import { useCallback, useState } from 'react'
import type { JoinResponse } from './protocol'
import { GameScreen } from './game/GameScreen'
import { ErrorToast } from './components/ErrorToast'
import { StatusBanner } from './components/StatusBanner'
import { Home } from './screens/Home'
import { Leaderboard } from './screens/Leaderboard'
import { Lobby } from './screens/Lobby'
import { Results } from './screens/Results'
import { forgetSeat, getSeat, readNickname, roomFromSearch, saveSeat, setRoomInUrl, writeNickname } from './session'
import { useRoom, type GoneReason } from './useRoom'

type Session = { code: string; token: string }

type AppState = {
  session: Session | null
  initialCode: string
}

function initialState(): AppState {
  const code = roomFromSearch(window.location.search)
  if (code === null) return { session: null, initialCode: '' }
  const seat = getSeat(window.localStorage, code)
  if (seat === null) return { session: null, initialCode: code }
  return { session: { code, token: seat.token }, initialCode: code }
}

function goneNotice(reason: GoneReason): string | null {
  if (reason === 'kicked') return 'You were removed from the room.'
  if (reason === 'invalid') return 'That room or seat is no longer available.'
  return null
}

type RoomViewProps = {
  session: Session
  onGone: (reason: GoneReason) => void
  onReconnect: () => void
}

function RoomView({ session, onGone, onReconnect }: RoomViewProps) {
  const room = useRoom(session.code, session.token, onGone)
  const { snapshot } = room

  let screen
  if (snapshot === null) {
    screen = <main className="p-4">Connecting…</main>
  } else if (snapshot.phase === 'lobby') {
    screen = <Lobby snapshot={snapshot} send={room.send} />
  } else if (snapshot.phase === 'playing') {
    screen = snapshot.match ? (
      <GameScreen snapshot={snapshot} send={room.send} turnToast={room.turnToast} />
    ) : (
      <main className="p-4">Connecting…</main>
    )
  } else {
    screen = <Results snapshot={snapshot} send={room.send} />
  }

  return (
    <>
      <StatusBanner status={room.status} onReconnect={onReconnect} />
      {screen}
      <ErrorToast notice={room.error} />
    </>
  )
}

export default function App() {
  const [initial] = useState(initialState)
  const [session, setSession] = useState<Session | null>(initial.session)
  const [initialCode, setInitialCode] = useState(initial.initialCode)
  const [view, setView] = useState<'home' | 'leaderboard'>('home')
  const [notice, setNotice] = useState<string | null>(null)
  const [connectKey, setConnectKey] = useState(0)

  const onEntered = useCallback((response: JoinResponse, nickname: string) => {
    writeNickname(window.localStorage, nickname)
    saveSeat(window.localStorage, response.code, { token: response.token, player_id: response.player_id })
    setRoomInUrl(response.code)
    setNotice(null)
    setSession({ code: response.code, token: response.token })
  }, [])

  const onGone = useCallback(
    (reason: GoneReason) => {
      if (session !== null) forgetSeat(window.localStorage, session.code)
      setRoomInUrl(null)
      setInitialCode('')
      setNotice(goneNotice(reason))
      setView('home')
      setSession(null)
    },
    [session],
  )

  const onReconnect = useCallback(() => setConnectKey((n) => n + 1), [])

  if (session !== null) {
    return (
      <RoomView
        key={`${session.code}:${session.token}:${connectKey}`}
        session={session}
        onGone={onGone}
        onReconnect={onReconnect}
      />
    )
  }

  if (view === 'leaderboard') return <Leaderboard onBack={() => setView('home')} />

  return (
    <Home
      initialNickname={readNickname(window.localStorage)}
      initialCode={initialCode}
      notice={notice}
      onEntered={onEntered}
      onLeaderboard={() => setView('leaderboard')}
    />
  )
}
