import { useState } from 'react'
import type { ReactNode } from 'react'
import { RANKS } from '../protocol'
import type { Rank } from '../protocol'
import type { Actions } from './logic'
import { rankPlural } from './logic'

type Dialog = 'call' | 'challenge' | 'leave' | null

type Props = {
  actions: Actions
  onCall: (rank: Rank) => void
  onPlay: () => void
  onPass: () => void
  onChallenge: () => void
  onLeave: () => void
}

const buttonClass = 'min-h-11 flex-1 rounded border border-gray-800 px-3 py-2 font-semibold'

function Modal({ title, children, onCancel }: { title: string; children: ReactNode; onCancel: () => void }) {
  return (
    <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/40 p-2 sm:items-center">
      <div role="dialog" aria-label={title} className="flex w-full max-w-sm flex-col gap-3 rounded bg-white p-4">
        <div className="font-semibold">{title}</div>
        {children}
        <button type="button" className="min-h-11 rounded border border-gray-500 px-3 py-2" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  )
}

export function ActionBar({ actions, onCall, onPlay, onPass, onChallenge, onLeave }: Props) {
  const [dialog, setDialog] = useState<Dialog>(null)
  const [rank, setRank] = useState<Rank | null>(null)
  const close = () => {
    setDialog(null)
    setRank(null)
  }
  const shown: Dialog =
    (dialog === 'call' && !actions.call) || (dialog === 'challenge' && !actions.challenge) ? null : dialog

  return (
    <>
      <div className="flex flex-wrap gap-2 px-2 py-2">
        {actions.call && (
          <button type="button" data-testid="btn-call" className={buttonClass} onClick={() => setDialog('call')}>
            Call
          </button>
        )}
        {actions.play && (
          <button type="button" data-testid="btn-play" className={buttonClass} onClick={onPlay}>
            Play
          </button>
        )}
        {actions.pass && (
          <button type="button" data-testid="btn-pass" className={buttonClass} onClick={onPass}>
            Pass
          </button>
        )}
        {actions.challenge && (
          <button
            type="button"
            data-testid="btn-challenge"
            className={`${buttonClass} text-red-700`}
            onClick={() => setDialog('challenge')}
          >
            Challenge
          </button>
        )}
      </div>
      <div className="flex justify-end px-2 pb-2">
        <button
          type="button"
          data-testid="btn-leave"
          className="min-h-11 rounded border border-gray-500 px-3 py-2 text-sm"
          onClick={() => (actions.leave === 'confirm' ? setDialog('leave') : onLeave())}
        >
          Leave
        </button>
      </div>
      {shown === 'call' && (
        <Modal title="Call a rank" onCancel={close}>
          <div className="grid grid-cols-4 gap-2">
            {RANKS.map((r) => (
              <button
                key={r}
                type="button"
                data-testid="rank-option"
                data-rank={r}
                aria-pressed={rank === r}
                className={`min-h-11 rounded border px-2 py-2 font-semibold ${
                  rank === r ? 'border-blue-700 bg-blue-600 text-white' : 'border-gray-700'
                }`}
                onClick={() => setRank(r)}
              >
                {r}
              </button>
            ))}
          </div>
          <button
            type="button"
            data-testid="btn-confirm-call"
            disabled={rank === null}
            className={`${buttonClass} disabled:opacity-40`}
            onClick={() => {
              if (rank === null) return
              onCall(rank)
              close()
            }}
          >
            {rank === null ? 'Pick a rank' : `Call ${rankPlural(rank)}`}
          </button>
        </Modal>
      )}
      {shown === 'challenge' && (
        <Modal title="Are you sure?" onCancel={close}>
          <button
            type="button"
            data-testid="btn-confirm-challenge"
            className={`${buttonClass} text-red-700`}
            onClick={() => {
              onChallenge()
              close()
            }}
          >
            Challenge
          </button>
        </Modal>
      )}
      {shown === 'leave' && (
        <Modal title="Are you sure? Your cards will be set aside" onCancel={close}>
          <button
            type="button"
            data-testid="btn-confirm-leave"
            className={buttonClass}
            onClick={() => {
              onLeave()
              close()
            }}
          >
            Leave
          </button>
        </Modal>
      )}
    </>
  )
}
