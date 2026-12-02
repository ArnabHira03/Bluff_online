import type { RoomStatus } from '../useRoom'

export function StatusBanner({ status, onReconnect }: { status: RoomStatus; onReconnect: () => void }) {
  if (status === 'reconnecting') {
    return (
      <div data-testid="status-banner" role="status" className="bg-amber-200 px-4 py-2 text-center">
        Reconnecting…
      </div>
    )
  }
  if (status === 'replaced') {
    return (
      <div
        data-testid="status-banner"
        role="status"
        className="flex items-center justify-between gap-2 bg-amber-200 px-4 py-2"
      >
        <span>Opened in another tab</span>
        <button type="button" className="rounded border px-3 py-1" onClick={onReconnect}>
          Reconnect
        </button>
      </div>
    )
  }
  return null
}
