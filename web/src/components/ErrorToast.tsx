import { useEffect, useState } from 'react'
import type { Notice } from '../useRoom'

export const ERROR_TOAST_MS = 3000

function Toast({ message }: { message: string }) {
  const [visible, setVisible] = useState(true)

  useEffect(() => {
    const timer = setTimeout(() => setVisible(false), ERROR_TOAST_MS)
    return () => clearTimeout(timer)
  }, [])

  if (!visible) return null
  return (
    <div
      data-testid="error-toast"
      role="alert"
      className="fixed inset-x-4 bottom-4 z-50 rounded bg-red-700 px-4 py-3 text-center text-white shadow"
    >
      {message}
    </div>
  )
}

export function ErrorToast({ notice }: { notice: Notice | null }) {
  if (notice === null) return null
  return <Toast key={notice.id} message={notice.message} />
}
