import { useEffect, useRef, useState } from 'react'
import {
  CLOSE_INVALID,
  CLOSE_KICKED,
  CLOSE_REPLACED,
  type ClientAction,
  type ClientMessage,
  type ServerMessage,
  type Snapshot,
} from './protocol'
import { socketUrl } from './session'

export type RoomStatus = 'connecting' | 'open' | 'reconnecting' | 'replaced' | 'gone'
export type Notice = { id: number; message: string }
export type GoneReason = 'invalid' | 'kicked' | 'left'
export type RoomConnection = {
  status: RoomStatus
  snapshot: Snapshot | null
  send: (action: ClientAction) => void
  turnToast: number
  error: Notice | null
}

export type CloseOutcome = 'replaced' | 'invalid' | 'kicked' | 'left' | 'retry'

export function classifyClose(code: number, leaving: boolean): CloseOutcome {
  if (code === CLOSE_REPLACED) return 'replaced'
  if (code === CLOSE_INVALID) return 'invalid'
  if (code === CLOSE_KICKED) return 'kicked'
  if (leaving) return 'left'
  return 'retry'
}

export function reconnectDelay(attempt: number): number {
  if (attempt <= 0) return 1000
  if (attempt === 1) return 2000
  return 3000
}

export function createStamper(): (action: ClientAction) => ClientMessage {
  let seq = 0
  return (action) => {
    seq += 1
    return { ...action, seq }
  }
}

export function parseServerMessage(data: unknown): ServerMessage | null {
  if (typeof data !== 'string') return null
  try {
    const parsed: unknown = JSON.parse(data)
    if (typeof parsed === 'object' && parsed !== null && typeof (parsed as { type?: unknown }).type === 'string') {
      return parsed as ServerMessage
    }
  } catch {
    return null
  }
  return null
}

type Controller = {
  send: (action: ClientAction) => void
}

let noticeCounter = 0

export function useRoom(code: string, token: string, onGone: (reason: GoneReason) => void): RoomConnection {
  const [status, setStatus] = useState<RoomStatus>('connecting')
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null)
  const [turnToast, setTurnToast] = useState(0)
  const [error, setError] = useState<Notice | null>(null)
  const onGoneRef = useRef(onGone)
  const controllerRef = useRef<Controller | null>(null)
  const [send] = useState(() => (action: ClientAction) => controllerRef.current?.send(action))

  useEffect(() => {
    onGoneRef.current = onGone
  }, [onGone])

  useEffect(() => {
    let disposed = false
    let gone = false
    let leaving = false
    let attempt = 0
    let socket: WebSocket | null = null
    let stamp = createStamper()
    let timer: ReturnType<typeof setTimeout> | null = null

    const finish = (reason: GoneReason) => {
      if (gone) return
      gone = true
      setStatus('gone')
      onGoneRef.current(reason)
    }

    const connect = () => {
      timer = null
      if (disposed || gone) return
      const ws = new WebSocket(socketUrl(window.location, code, token))
      socket = ws
      stamp = createStamper()
      ws.onopen = () => {
        if (disposed || socket !== ws) return
        attempt = 0
        setStatus('open')
      }
      ws.onmessage = (event) => {
        if (disposed || gone || socket !== ws) return
        const message = parseServerMessage(event.data)
        if (message === null) return
        if (message.type === 'snapshot') setSnapshot(message.snapshot)
        else if (message.type === 'turn_toast') setTurnToast((n) => n + 1)
        else if (message.type === 'error') {
          noticeCounter += 1
          setError({ id: noticeCounter, message: message.message })
        } else if (message.type === 'kicked') finish('kicked')
      }
      ws.onclose = (event) => {
        if (disposed || gone || socket !== ws) return
        socket = null
        const outcome = classifyClose(event.code, leaving)
        if (outcome === 'replaced') setStatus('replaced')
        else if (outcome === 'retry') {
          setStatus('reconnecting')
          timer = setTimeout(connect, reconnectDelay(attempt))
          attempt += 1
        } else finish(outcome)
      }
    }

    controllerRef.current = {
      send: (action) => {
        if (disposed || gone || socket === null || socket.readyState !== WebSocket.OPEN) return
        if (action.type === 'leave') leaving = true
        socket.send(JSON.stringify(stamp(action)))
      },
    }

    timer = setTimeout(connect, 0)

    return () => {
      disposed = true
      controllerRef.current = null
      if (timer !== null) clearTimeout(timer)
      if (socket !== null) socket.close()
      socket = null
    }
  }, [code, token])

  return { status, snapshot, send, turnToast, error }
}
