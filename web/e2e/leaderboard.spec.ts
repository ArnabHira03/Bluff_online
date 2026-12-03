import { expect, test, type APIRequestContext, type Page } from '@playwright/test'
import {
  closePlayers,
  expectResults,
  newDriver,
  openPlayer,
  playToEnd,
  setupRoom,
  startMatch,
  tid,
  type Player,
} from './support'

type Result = 'placed' | 'unplaced' | 'leaver'

type Ranked = { name: string; result: Result; place: number | null }

type Entry = {
  nickname: string
  matches_played: number
  wins: number
  average_finish: number
  successful_challenges: number
  caught_bluffing: number
  bluffs_got_away: number
}

type MatchPlayer = {
  nickname: string
  seat: number
  result: Result
  placement: number | null
  successful_challenges: number
  caught_bluffing: number
  bluffs_got_away: number
}

type MatchRecord = { id: number; started_at: string; ended_at: string; player_count: number; players: MatchPlayer[] }

const ISO_UTC = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/

let open: Player[] = []

test.afterEach(async () => {
  await closePlayers(open)
  open = []
})

async function getJson<T>(request: APIRequestContext, path: string): Promise<T> {
  const response = await request.get(path)
  expect(response.status(), `GET ${path}`).toBe(200)
  return (await response.json()) as T
}

async function openLeaderboard(page: Page): Promise<void> {
  await expect(tid(page, 'screen-home')).toBeVisible()
  await page.getByRole('button', { name: 'Leaderboard' }).click()
  await expect(tid(page, 'screen-leaderboard')).toBeVisible()
  await expect(tid(page, 'leaderboard-empty').or(tid(page, 'leaderboard-row').first())).toBeVisible()
}

function row(page: Page, nickname: string) {
  return page.locator(`[data-testid="leaderboard-row"][data-nickname="${nickname}"]`)
}

async function readRanking(page: Page, players: Player[]): Promise<Ranked[]> {
  const rows = tid(page, 'ranking-row')
  const ranked: Ranked[] = []
  for (let index = 0; index < (await rows.count()); index += 1) {
    const current = rows.nth(index)
    const id = await current.getAttribute('data-player-id')
    const player = players.find((candidate) => candidate.id === id)
    expect(player, `ranking row ${index} belongs to a seated player`).toBeDefined()
    const result = (await current.getAttribute('data-result')) as Result
    expect(result, `ranking row ${index} result`).toMatch(/^(placed|unplaced|leaver)$/)
    const place = (await current.getAttribute('data-place')) ?? ''
    expect(place, `ranking row ${index} place`).toMatch(result === 'placed' ? /^\d+$/ : /^$/)
    ranked.push({ name: (player as Player).name, result, place: result === 'placed' ? Number(place) : null })
  }
  return ranked
}

function expectedAverage(entry: Ranked, placedCount: number): number {
  if (entry.result === 'placed') return entry.place as number
  if (entry.result === 'unplaced') return placedCount + 1
  return placedCount + 2
}

test('a finished match shows up in the leaderboard and the match history', async ({ browser }) => {
  const suffix = Date.now().toString(36).slice(-5)
  const names = [`Ada${suffix}`, `Bram${suffix}`, `Cleo${suffix}`, `Dev${suffix}`]

  const viewer = await openPlayer(browser, 'viewer')
  open = [viewer]
  await viewer.page.goto('/')
  await openLeaderboard(viewer.page)
  for (const name of names) await expect(row(viewer.page, name), `${name} not on the leaderboard yet`).toHaveCount(0)
  const before = await getJson<MatchRecord[]>(viewer.page.request, '/api/matches')
  const previousId = before.length > 0 ? before[0].id : 0
  const beforeEntries = await getJson<Entry[]>(viewer.page.request, '/api/leaderboard')
  for (const name of names) expect(beforeEntries.find((entry) => entry.nickname === name)).toBeUndefined()

  const { players } = await setupRoom(browser, names)
  open = [viewer, ...players]
  const [host] = players
  await startMatch(host, players)
  const driver = newDriver(players, 4242)
  await test.step('play to the end', async () => {
    await playToEnd(driver)
  })
  test.info().annotations.push({ type: 'moves', description: String(driver.moves) })
  await expectResults(players, players)

  const ranking = await readRanking(host.page, players)
  expect(ranking.map((entry) => entry.name).sort()).toEqual([...names].sort())
  expect(ranking.filter((entry) => entry.result === 'leaver')).toHaveLength(0)
  const placed = ranking.filter((entry) => entry.result === 'placed')
  expect(placed.map((entry) => entry.place), 'podium of 2 for 4 players').toEqual([1, 2])
  const winner = ranking[0]
  expect(winner.place).toBe(1)

  await test.step('leave Results and open the Leaderboard', async () => {
    for (const player of players) {
      await tid(player.page, 'btn-leave-room').click()
      await expect(tid(player.page, 'screen-home'), `${player.name} back Home`).toBeVisible()
    }
    await openLeaderboard(host.page)
  })

  const page = host.page
  const entries = await getJson<Entry[]>(page.request, '/api/leaderboard')
  const matches = await getJson<MatchRecord[]>(page.request, '/api/matches')

  await test.step('standings', async () => {
    await expect(tid(page, 'leaderboard-empty')).toHaveCount(0)
    const ours = entries.filter((entry) => names.includes(entry.nickname))
    expect(ours, 'one leaderboard entry per player').toHaveLength(names.length)
    expect(ours.filter((entry) => entry.wins === 1).map((entry) => entry.nickname), 'exactly one winner').toEqual([winner.name])
    for (const ranked of ranking) {
      const entry = ours.find((candidate) => candidate.nickname === ranked.name) as Entry
      expect(entry.matches_played, `${ranked.name} matches played`).toBe(1)
      expect(entry.wins, `${ranked.name} wins`).toBe(ranked.place === 1 ? 1 : 0)
      expect(entry.average_finish, `${ranked.name} average finish`).toBe(expectedAverage(ranked, placed.length))
      for (const stat of [entry.successful_challenges, entry.caught_bluffing, entry.bluffs_got_away]) {
        expect(Number.isInteger(stat) && stat >= 0).toBe(true)
      }
      const current = row(page, ranked.name)
      const cell = (stat: string) => current.locator(`[data-stat="${stat}"]`)
      await expect(current, `${ranked.name} has one leaderboard row`).toHaveCount(1)
      await expect(cell('nickname')).toHaveText(ranked.name)
      await expect(cell('rank')).toHaveText(/^\d+$/)
      await expect(cell('matches_played'), `${ranked.name} matches cell`).toHaveText('1')
      await expect(cell('wins'), `${ranked.name} wins cell`).toHaveText(String(entry.wins))
      await expect(cell('average_finish'), `${ranked.name} average cell`).toHaveText(entry.average_finish.toFixed(2))
      await expect(cell('successful_challenges')).toHaveText(String(entry.successful_challenges))
      await expect(cell('caught_bluffing')).toHaveText(String(entry.caught_bluffing))
      await expect(cell('bluffs_got_away')).toHaveText(String(entry.bluffs_got_away))
    }
    const order = await tid(page, 'leaderboard-row').evaluateAll((elements) => elements.map((el) => el.getAttribute('data-nickname')))
    expect(order, 'rows follow the API order').toEqual(entries.map((entry) => entry.nickname))
    expect(order.indexOf(winner.name), 'winner ranks above the other players of this match').toBeLessThan(
      Math.min(...ranking.slice(1).map((entry) => order.indexOf(entry.name))),
    )
  })

  await test.step('match history', async () => {
    const newest = matches[0]
    expect(newest.id, 'a new match was recorded').toBeGreaterThan(previousId)
    expect(matches.filter((match) => match.id > previousId), 'exactly one new match').toHaveLength(1)
    expect(newest.player_count).toBe(4)
    expect(newest.started_at).toMatch(ISO_UTC)
    expect(newest.ended_at).toMatch(ISO_UTC)
    expect(newest.ended_at >= newest.started_at).toBe(true)
    expect(newest.players.map((player) => player.nickname), 'history in Results order').toEqual(ranking.map((entry) => entry.name))
    expect(newest.players.map((player) => player.result)).toEqual(ranking.map((entry) => entry.result))
    expect(newest.players.map((player) => player.placement)).toEqual(ranking.map((entry) => entry.place))
    expect([...newest.players.map((player) => player.seat)].sort()).toEqual([0, 1, 2, 3])
    for (const player of newest.players) {
      const entry = entries.find((candidate) => candidate.nickname === player.nickname) as Entry
      expect(player.successful_challenges).toBe(entry.successful_challenges)
      expect(player.caught_bluffing).toBe(entry.caught_bluffing)
      expect(player.bluffs_got_away).toBe(entry.bluffs_got_away)
    }

    const firstRow = tid(page, 'match-row').first()
    await expect(firstRow).toHaveAttribute('data-match-id', String(newest.id))
    await expect(firstRow).toContainText('4 players')
    const shown = firstRow.getByTestId('match-player')
    await expect(shown).toHaveCount(ranking.length)
    for (const [index, ranked] of ranking.entries()) {
      await expect(shown.nth(index), `history row ${index}`).toHaveAttribute('data-nickname', ranked.name)
      await expect(shown.nth(index), `${ranked.name} result`).toHaveAttribute('data-result', ranked.result)
      await expect(shown.nth(index)).toContainText(ranked.place === 1 ? '1st' : ranked.place === 2 ? '2nd' : 'unplaced')
    }
  })

  await test.step('a fresh page shows the same standings', async () => {
    await viewer.page.goto('/')
    await openLeaderboard(viewer.page)
    for (const name of names) await expect(row(viewer.page, name)).toHaveCount(1)
    await expect(tid(viewer.page, 'match-row').first()).toHaveAttribute('data-match-id', String(matches[0].id))
  })
})
