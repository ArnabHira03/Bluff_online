import type { Member } from '../../protocol'

export type PadLine = { number: number; member: Member | null }

export function padLines(members: readonly Member[], size: number): PadLine[] {
  const lines: PadLine[] = []
  for (let i = 0; i < Math.max(size, members.length); i += 1) {
    lines.push({ number: i + 1, member: members[i] ?? null })
  }
  return lines
}

export function nextTimerIndex(current: number, key: string, count: number): number | null {
  if (key === 'ArrowRight' || key === 'ArrowDown') return (current + 1) % count
  if (key === 'ArrowLeft' || key === 'ArrowUp') return (current - 1 + count) % count
  if (key === 'Home') return 0
  if (key === 'End') return count - 1
  return null
}
