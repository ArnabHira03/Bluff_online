import { ApiError, getLeaderboard, getMatches } from '../api'
import type { LeaderboardEntry, MatchRecord, MatchRecordPlayer } from '../protocol'
import { ordinal } from './format'

export type LeaderboardData = { entries: LeaderboardEntry[]; matches: MatchRecord[] }

export function averageFinishLabel(value: number): string {
  return value.toFixed(2)
}

export function matchPlayerLabel(player: MatchRecordPlayer): string {
  if (player.result === 'leaver') return 'left'
  if (player.result === 'unplaced' || player.placement === null) return 'unplaced'
  return ordinal(player.placement)
}

export function endedAtLabel(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

export function playerCountLabel(count: number): string {
  return count === 1 ? '1 player' : `${count} players`
}

export function loadErrorMessage(caught: unknown): string {
  return caught instanceof ApiError ? caught.message : 'something went wrong'
}

export async function loadLeaderboardData(): Promise<LeaderboardData> {
  const [entries, matches] = await Promise.all([getLeaderboard(), getMatches()])
  return { entries, matches }
}
