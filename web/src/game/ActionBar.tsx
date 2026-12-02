import { useState } from 'react'
import { RANKS } from '../protocol'
import type { Rank } from '../protocol'
import type { Actions } from './logic'
import { rankPlural } from './logic'
import { Sheet, dangerButton, primaryButton, secondaryButton } from './Sheet'

type Dialog = 'call' | 'challenge' | null

type Props = {
  actions: Actions
  onCall: (rank: Rank) => void
  onPlay: () => void
  onPass: () => void
  onChallenge: () => void
}

export function ActionBar({ actions, onCall, onPlay, onPass, onChallenge }: Props) {
  const [dialog, setDialog] = useState<Dialog>(null)
  const [rank, setRank] = useState<Rank | null>(null)
  const close = () => {
    setDialog(null)
    setRank(null)
  }
  const shown: Dialog =
    (dialog === 'call' && !actions.call) || (dialog === 'challenge' && !actions.challenge) ? null : dialog
  const secondary = (actions.pass ? 1 : 0) + (actions.challenge ? 1 : 0)
  const hasPrimary = actions.call || actions.play

  if (secondary === 0 && !hasPrimary && shown === null) return null

  return (
    <>
      <div className="flex flex-col gap-2.5 pt-1">
        {secondary > 0 && (
          <div className={`grid gap-2.5 ${secondary === 2 ? 'grid-cols-2' : 'grid-cols-1'}`}>
            {actions.pass && (
              <button type="button" data-testid="btn-pass" className={secondaryButton} onClick={onPass}>
                Pass
              </button>
            )}
            {actions.challenge && (
              <button type="button" data-testid="btn-challenge" className={dangerButton} onClick={() => setDialog('challenge')}>
                Challenge
              </button>
            )}
          </div>
        )}
        {actions.call && (
          <button type="button" data-testid="btn-call" className={primaryButton} onClick={() => setDialog('call')}>
            Call
          </button>
        )}
        {actions.play && (
          <button type="button" data-testid="btn-play" className={primaryButton} onClick={onPlay}>
            Play
          </button>
        )}
      </div>
      {shown === 'call' && (
        <Sheet title="Call a rank" onCancel={close}>
          <div className="grid grid-cols-5 gap-2">
            {RANKS.map((r) => (
              <button
                key={r}
                type="button"
                data-testid="rank-option"
                data-rank={r}
                aria-pressed={rank === r}
                className={`index flex h-16 items-start rounded-[7px] bg-face px-2 pt-1.5 text-[22px] leading-none transition-transform ${
                  rank === r
                    ? '-translate-y-1 text-pip shadow-[0_0_0_2px_var(--color-pip),0_8px_14px_#16161a33]'
                    : 'shadow-card'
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
            className={primaryButton}
            onClick={() => {
              if (rank === null) return
              onCall(rank)
              close()
            }}
          >
            {rank === null ? 'Pick a rank' : `Call ${rankPlural(rank)}`}
          </button>
        </Sheet>
      )}
      {shown === 'challenge' && (
        <Sheet title="Are you sure?" onCancel={close}>
          <button
            type="button"
            data-testid="btn-confirm-challenge"
            className={dangerButton}
            onClick={() => {
              onChallenge()
              close()
            }}
          >
            Challenge
          </button>
        </Sheet>
      )}
    </>
  )
}
