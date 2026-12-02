import type { Standing, TurnTimer } from '../protocol'

export const MIN_PLAYERS = 3
export const MAX_PLAYERS = 12

export const TIMER_OPTIONS: readonly TurnTimer[] = [null, 15, 30, 60]

export function canStart(memberCount: number): boolean {
  return memberCount >= MIN_PLAYERS && memberCount <= MAX_PLAYERS
}

export function timerLabel(timer: TurnTimer): string {
  return timer === null ? 'Off' : `${timer} s`
}

export function timerToValue(timer: TurnTimer): string {
  return timer === null ? 'off' : String(timer)
}

export function valueToTimer(value: string): TurnTimer {
  if (value === '15') return 15
  if (value === '30') return 30
  if (value === '60') return 60
  return null
}

export function ordinal(n: number): string {
  const mod100 = n % 100
  if (mod100 >= 11 && mod100 <= 13) return `${n}th`
  const mod10 = n % 10
  if (mod10 === 1) return `${n}st`
  if (mod10 === 2) return `${n}nd`
  if (mod10 === 3) return `${n}rd`
  return `${n}th`
}

export function placeLabel(standing: Standing): string {
  return standing.place === null ? '–' : ordinal(standing.place)
}

export function resultLabel(standing: Standing): string {
  if (standing.result === 'placed') return 'Placed'
  if (standing.result === 'unplaced') return 'Unplaced'
  return 'Leaver'
}
