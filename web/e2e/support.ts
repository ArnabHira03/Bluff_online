import { expect, test, devices, type Browser, type BrowserContext, type Locator, type Page } from '@playwright/test'

export type Player = {
  name: string
  context: BrowserContext
  page: Page
  id: string
}

export type Rank = '2' | '3' | '4' | '5' | '6' | '7' | '8' | '9' | '10' | 'J' | 'Q' | 'K' | 'A'

export const RANKS: Rank[] = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

export const PLURAL: Record<Rank, string> = {
  '2': 'twos',
  '3': 'threes',
  '4': 'fours',
  '5': 'fives',
  '6': 'sixes',
  '7': 'sevens',
  '8': 'eights',
  '9': 'nines',
  '10': 'tens',
  J: 'jacks',
  Q: 'queens',
  K: 'kings',
  A: 'aces',
}

export function rankFromBadge(text: string): Rank | null {
  const lower = text.toLowerCase()
  for (const rank of RANKS) {
    if (new RegExp(`\\b${PLURAL[rank]}\\b`).test(lower)) return rank
  }
  return null
}

export function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

export function seededRandom(seed: number): () => number {
  let state = seed >>> 0
  return () => {
    state = (state + 0x6d2b79f5) >>> 0
    let t = state
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function tid(page: Page, id: string): Locator {
  return page.getByTestId(id)
}

export async function openPlayer(browser: Browser, name: string): Promise<Player> {
  const baseURL = test.info().project.use.baseURL
  const context = await browser.newContext({ ...devices['Pixel 7'], baseURL })
  const page = await context.newPage()
  return { name, context, page, id: '' }
}

export async function closePlayers(players: Player[]): Promise<void> {
  for (const player of players) await player.context.close().catch(() => undefined)
}

export function roomFromUrl(page: Page): string | null {
  return new URL(page.url()).searchParams.get('room')
}

export async function seatId(page: Page, code: string): Promise<string> {
  return page.evaluate((roomCode) => {
    const raw = window.localStorage.getItem('bluff.seats')
    const seats = raw ? (JSON.parse(raw) as Record<string, { player_id?: string }>) : {}
    return seats[roomCode]?.player_id ?? ''
  }, code)
}

export async function createRoom(player: Player): Promise<string> {
  const { page } = player
  await page.goto('/')
  await expect(tid(page, 'screen-home')).toBeVisible()
  await tid(page, 'input-nickname').fill(player.name)
  await tid(page, 'btn-create').click()
  await expect(tid(page, 'screen-lobby')).toBeVisible()
  await expect.poll(() => roomFromUrl(page), { message: 'room code in the URL after create' }).toMatch(/^[A-Z2-9]{4}$/)
  const code = roomFromUrl(page) as string
  await expect(tid(page, 'room-code')).toContainText(code)
  player.id = await seatId(page, code)
  expect(player.id, 'seat stored in localStorage after create').toMatch(/^[0-9a-f]{8}$/)
  return code
}

export async function shareLink(page: Page): Promise<string> {
  const link = tid(page, 'share-link')
  await expect(link).toBeVisible()
  const raw = await link.evaluate((el) => {
    if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement) return el.value
    if (el instanceof HTMLAnchorElement) return el.href || el.textContent || ''
    return el.textContent || ''
  })
  const match = raw.match(/https?:\/\/[^\s"'<>]+/)
  expect(match, `share link text "${raw}"`).not.toBeNull()
  return (match as RegExpMatchArray)[0]
}

export async function joinViaLink(player: Player, link: string, code: string): Promise<void> {
  const { page } = player
  await page.goto(link)
  await expect(tid(page, 'screen-home')).toBeVisible()
  await expect(tid(page, 'input-code')).toHaveValue(new RegExp(`^${code}$`, 'i'))
  await tid(page, 'input-nickname').fill(player.name)
  await tid(page, 'btn-join').click()
  await expect(tid(page, 'screen-lobby')).toBeVisible()
  player.id = await seatId(page, code)
  expect(player.id, `seat stored for ${player.name}`).toMatch(/^[0-9a-f]{8}$/)
}

export async function joinViaCode(player: Player, code: string): Promise<void> {
  const { page } = player
  await page.goto('/')
  await expect(tid(page, 'screen-home')).toBeVisible()
  await tid(page, 'input-nickname').fill(player.name)
  await tid(page, 'input-code').fill(code)
  await tid(page, 'btn-join').click()
  await expect(tid(page, 'screen-lobby')).toBeVisible()
  expect(roomFromUrl(page)).toBe(code)
  player.id = await seatId(page, code)
  expect(player.id, `seat stored for ${player.name}`).toMatch(/^[0-9a-f]{8}$/)
}

export async function expectMembers(players: Player[], members: Player[]): Promise<void> {
  for (const player of players) {
    await expect(tid(player.page, 'member'), `${player.name} sees ${members.length} members`).toHaveCount(members.length)
    for (const member of members) {
      await expect(player.page.locator(`[data-testid="member"][data-player-id="${member.id}"]`)).toContainText(member.name)
    }
  }
}

export async function setupRoom(
  browser: Browser,
  names: string[],
  prepare?: (players: Player[]) => Promise<void>,
): Promise<{ code: string; players: Player[] }> {
  const players: Player[] = []
  for (const name of names) players.push(await openPlayer(browser, name))
  if (prepare) await prepare(players)
  const [host, ...rest] = players
  const code = await createRoom(host)
  const link = await shareLink(host.page)
  expect(link).toContain(`?room=${code}`)
  for (const [index, player] of rest.entries()) {
    if (index % 2 === 0) await joinViaLink(player, link, code)
    else await joinViaCode(player, code)
  }
  await expectMembers(players, players)
  return { code, players }
}

export async function startMatch(host: Player, players: Player[]): Promise<void> {
  await expect(tid(host.page, 'btn-start')).toBeEnabled()
  await tid(host.page, 'btn-start').click()
  for (const player of players) await expect(tid(player.page, 'screen-game'), `${player.name} on the game screen`).toBeVisible()
}

export async function expectOpponents(players: Player[], seats: Player[]): Promise<void> {
  for (const player of players) {
    const others = seats.filter((seat) => seat.id !== player.id)
    await expect(tid(player.page, 'opponent-chip'), `${player.name} sees every other seat`).toHaveCount(others.length)
    for (const other of others) {
      await expect(player.page.locator(`[data-testid="opponent-chip"][data-player-id="${other.id}"]`)).toContainText(other.name)
    }
    await expect(player.page.locator(`[data-testid="opponent-chip"][data-player-id="${player.id}"]`)).toHaveCount(0)
  }
}

export async function pileCount(page: Page): Promise<number> {
  const text = (await tid(page, 'pile-count').textContent()) ?? ''
  const match = text.match(/(\d+)/)
  if (!match) throw new Error(`pile-count has no number: "${text}"`)
  return Number(match[1])
}

type Stack = { rank: string; count: number }

export async function handStacks(page: Page): Promise<Stack[]> {
  return tid(page, 'hand-stack').evaluateAll((els) =>
    els.map((el) => {
      const text = el.textContent ?? ''
      const match = text.match(/[×x]\s*(\d+)/)
      return { rank: el.getAttribute('data-rank') ?? '', count: match ? Number(match[1]) : 1 }
    }),
  )
}

export async function handSignature(page: Page): Promise<string[]> {
  return tid(page, 'hand-stack').evaluateAll((els) => els.map((el) => `${el.getAttribute('data-rank')}:${(el.textContent ?? '').replace(/\s+/g, ' ').trim()}`))
}

export async function clearSelection(page: Page): Promise<void> {
  const lifted = tid(page, 'lifted-card')
  if ((await lifted.count()) === 0) return
  const clear = tid(page, 'btn-clear')
  if (await clear.isVisible()) {
    await clear.click()
  } else {
    while ((await lifted.count()) > 0) await lifted.first().click()
  }
  await expect(lifted, 'selection cleared').toHaveCount(0)
}

export async function lift(page: Page, rank: string, wanted: number): Promise<number> {
  const lifted = tid(page, 'lifted-card')
  const start = await lifted.count()
  for (let i = 0; i < wanted; i += 1) {
    const stack = page.locator(`[data-testid="hand-stack"][data-rank="${rank}"]`)
    if ((await stack.count()) === 0) break
    const before = await lifted.count()
    await stack.first().click()
    const grew = await expect
      .poll(() => lifted.count(), { timeout: 2_000 })
      .toBeGreaterThan(before)
      .then(
        () => true,
        () => false,
      )
    if (!grew) break
  }
  return (await lifted.count()) - start
}

export async function expectClaimLog(page: Page, pattern: RegExp, message: string): Promise<void> {
  const log = tid(page, 'claim-log')
  if (!(await log.isVisible())) {
    await tid(page, 'btn-claim-log').click()
    await expect(log, 'claim log opens from its toggle').toBeVisible()
  }
  await expect(log, message).toContainText(pattern)
  await tid(page, 'btn-claim-log').click()
  await expect(log, 'claim log closes from its toggle').toBeHidden()
}

async function signature(page: Page): Promise<string> {
  return page.evaluate(() => {
    const q = (id: string) => document.querySelector(`[data-testid="${id}"]`)
    const text = (id: string) => (q(id)?.textContent ?? '').replace(/\s+/g, ' ')
    const stacks = Array.from(document.querySelectorAll('[data-testid="hand-stack"]'))
      .map((el) => `${el.getAttribute('data-rank')}:${el.textContent}`)
      .join(',')
    return [
      text('pile-count'),
      text('round-rank'),
      text('claim-log'),
      stacks,
      String(Boolean(q('btn-pass'))),
      String(Boolean(q('btn-challenge'))),
      String(Boolean(q('screen-results'))),
      String(Boolean(q('screen-game'))),
    ].join('|')
  })
}

export type PauseKind = 'reveal' | 'review' | 'banner'

export type PageState = {
  screen: string
  turn: boolean
  pause: PauseKind | null
  pass: boolean
  challenge: boolean
  pile: number | null
  noCall: boolean
  stacks: number
  reviewIds: string
}

export async function pageState(page: Page): Promise<PageState> {
  return page
    .evaluate(() => {
      const q = (id: string) => document.querySelector(`[data-testid="${id}"]`)
      const screen = ['screen-home', 'screen-lobby', 'screen-game', 'screen-results', 'screen-leaderboard'].find((id) => q(id)) ?? 'none'
      const pause = q('pile-review') ? 'review' : q('reveal') ? 'reveal' : q('review-banner') ? 'banner' : null
      const pileText = q('pile-count')?.textContent ?? ''
      const pileMatch = pileText.match(/(\d+)/)
      return {
        screen,
        turn: q('my-status')?.getAttribute('data-turn') === 'true',
        pause: pause as 'reveal' | 'review' | 'banner' | null,
        pass: Boolean(q('btn-pass')),
        challenge: Boolean(q('btn-challenge')),
        pile: pileMatch ? Number(pileMatch[1]) : null,
        noCall: /no call yet/i.test(q('round-rank')?.textContent ?? ''),
        stacks: document.querySelectorAll('[data-testid="hand-stack"]').length,
        reviewIds: Array.from(document.querySelectorAll('[data-testid="review-card"]'))
          .map((el) => el.getAttribute('data-card-id'))
          .join(','),
      }
    })
    .catch(() => ({ screen: 'none', turn: false, pause: null, pass: false, challenge: false, pile: null, noCall: false, stacks: 0, reviewIds: '' }))
}

export async function describeTable(players: Player[]): Promise<string> {
  const lines: string[] = []
  for (const player of players) {
    const info = await player.page
      .evaluate(() => {
        const q = (id: string) => document.querySelector(`[data-testid="${id}"]`)
        const screen = ['screen-home', 'screen-lobby', 'screen-game', 'screen-results', 'screen-leaderboard'].find((id) => q(id)) ?? 'none'
        const buttons = ['btn-call', 'btn-play', 'btn-pass', 'btn-challenge', 'btn-leave'].filter((id) => q(id)).join(',')
        const stacks = Array.from(document.querySelectorAll('[data-testid="hand-stack"]'))
          .map((el) => el.getAttribute('data-rank'))
          .join(',')
        const pause = ['reveal', 'pile-review', 'review-banner'].filter((id) => q(id)).join(',')
        const countdowns = Array.from(document.querySelectorAll('[data-testid="turn-countdown"]'))
          .map((el) => `${el.getAttribute('data-player-id')}=${el.textContent}`)
          .join(',')
        const turn = q('my-status')?.getAttribute('data-turn') ?? ''
        const toast = q('turn-toast')?.textContent ?? ''
        const error = q('error-toast')?.textContent ?? ''
        const banner = q('status-banner')?.textContent ?? ''
        return `screen=${screen} turn=${turn} pause=[${pause}] countdown=[${countdowns}] pile="${q('pile-count')?.textContent ?? ''}" rank="${q('round-rank')?.textContent ?? ''}" claims="${q('btn-claim-log')?.textContent ?? ''}" buttons=[${buttons}] hand=[${stacks}] toast="${toast}" error="${error}" banner="${banner}"`
      })
      .catch((err: unknown) => `unreadable: ${String(err)}`)
    lines.push(`${player.name} (${player.id}): ${info}`)
  }
  return lines.join('\n')
}

type Turn = { kind: 'over' } | { kind: 'lead'; player: Player } | { kind: 'follow'; player: Player }

export type Driver = {
  players: Player[]
  rng: () => number
  moves: number
  expectToast: boolean
  log: string[]
  review: string | null
  reviewsTapped: number
  reviewsWaited: number
}

export function newDriver(players: Player[], seed: number): Driver {
  return { players: [...players], rng: seededRandom(seed), moves: 0, expectToast: true, log: [], review: null, reviewsTapped: 0, reviewsWaited: 0 }
}

export async function tapReview(page: Page): Promise<void> {
  await tid(page, 'pile-review').click({ position: { x: 12, y: 12 }, timeout: 2_000 })
}

async function handleReviews(driver: Driver, states: PageState[]): Promise<void> {
  for (const [index, state] of states.entries()) {
    if (state.pause !== 'review') continue
    const player = driver.players[index]
    const key = `${player.id}:${state.reviewIds}`
    if (driver.review === key) continue
    driver.review = key
    if (driver.rng() < 0.1) {
      driver.reviewsWaited += 1
      driver.log.push(`${player.name} waits out the pile review`)
    } else {
      driver.reviewsTapped += 1
      driver.log.push(`${player.name} skips the pile review`)
      await tapReview(player.page).catch(() => undefined)
    }
  }
}

export async function settlePauses(driver: Driver, timeoutMs = 30_000): Promise<void> {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    const states = await Promise.all(driver.players.map((player) => pageState(player.page)))
    if (!states.some((state) => state.pause !== null)) {
      driver.review = null
      return
    }
    await handleReviews(driver, states)
    await driver.players[0].page.waitForTimeout(150)
  }
  throw new Error(`Pause did not end within ${timeoutMs} ms.\nLast moves:\n${driver.log.slice(-10).join('\n')}\n${await describeTable(driver.players)}`)
}

async function findTurn(driver: Driver, timeoutMs: number): Promise<Turn> {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    const states = await Promise.all(driver.players.map((player) => pageState(player.page)))
    if (states.some((state) => state.screen === 'screen-results')) return { kind: 'over' }
    if (states.some((state) => state.pause !== null)) {
      await handleReviews(driver, states)
    } else {
      driver.review = null
      for (const [index, state] of states.entries()) {
        if (state.screen !== 'screen-game' || !state.turn) continue
        if (state.pass) return { kind: 'follow', player: driver.players[index] }
        if (state.pile === 0 && state.noCall && state.stacks > 0) return { kind: 'lead', player: driver.players[index] }
      }
    }
    await driver.players[0].page.waitForTimeout(150)
  }
  throw new Error(`Match stalled: no player had a turn for ${timeoutMs} ms.\nLast moves:\n${driver.log.slice(-10).join('\n')}\n${await describeTable(driver.players)}`)
}

async function waitForUpdate(player: Player, before: string, action: string, players: Player[]): Promise<void> {
  const deadline = Date.now() + 10_000
  while (Date.now() < deadline) {
    if ((await signature(player.page)) !== before) return
    await player.page.waitForTimeout(50)
  }
  throw new Error(`${player.name}'s ${action} produced no visible update within 10 s.\n${await describeTable(players)}`)
}

async function observerFor(driver: Driver, actor: Player): Promise<Player | null> {
  for (const player of driver.players) {
    if (player === actor) continue
    if (await tid(player.page, 'screen-game').isVisible()) return player
  }
  return null
}

async function matchOver(driver: Driver): Promise<boolean> {
  for (const player of driver.players) {
    if (await tid(player.page, 'screen-results').isVisible()) return true
  }
  return false
}

async function expectAllPiles(driver: Driver, expected: number, context: string): Promise<void> {
  for (const player of driver.players) {
    if (await tid(player.page, 'screen-results').isVisible()) return
    await expect(tid(player.page, 'pile-count'), `${player.name} pile after ${context}`).toHaveText(new RegExp(`(^|\\D)${expected}(\\D|$)`))
  }
}

async function expectAllRoundRank(driver: Driver, pattern: RegExp, context: string): Promise<void> {
  for (const player of driver.players) {
    if (await tid(player.page, 'screen-results').isVisible()) return
    await expect(tid(player.page, 'round-rank'), `${player.name} round rank after ${context}`).toHaveText(pattern)
  }
}

async function expectAfterChallenge(driver: Driver, context: string): Promise<void> {
  for (const player of driver.players) {
    await expect
      .poll(
        async () => {
          const state = await pageState(player.page)
          if (state.screen === 'screen-results') return 'ok'
          if (state.pause === null) return `no pause on ${state.screen}`
          if (state.pile !== 0) return `pile ${state.pile}`
          if (state.pass || state.challenge) return 'turn actions shown during the pause'
          return 'ok'
        },
        { message: `${player.name} sees the challenge pause with an empty pile after ${context}`, timeout: 8_000 },
      )
      .toBe('ok')
  }
}

async function expectClaim(driver: Driver, actor: Player, pattern: RegExp, context: string): Promise<void> {
  const observer = await observerFor(driver, actor)
  if (!observer) return
  await expectClaimLog(observer.page, pattern, `${observer.name} claim log after ${context}`)
}

async function expectNoErrorToast(player: Player, context: string): Promise<void> {
  const toast = tid(player.page, 'error-toast')
  if (await toast.isVisible()) {
    throw new Error(`Unexpected error toast for ${player.name} after ${context}: "${await toast.textContent()}"`)
  }
}

async function leadMove(driver: Driver, actor: Player): Promise<void> {
  const { page } = actor
  await expect(tid(page, 'round-rank'), `${actor.name} sees no call yet as lead`).toHaveText(/no call yet/i)
  await clearSelection(page)
  const stacks = await handStacks(page)
  const ranked = stacks.filter((stack) => stack.rank !== 'joker')
  let liftRank: string
  let callRank: Rank
  if (ranked.length > 0) {
    ranked.sort((a, b) => b.count - a.count)
    const pick = driver.rng() < 0.7 ? ranked[0] : ranked[Math.floor(driver.rng() * ranked.length)]
    liftRank = pick.rank
    callRank = pick.rank as Rank
  } else {
    liftRank = 'joker'
    callRank = RANKS[Math.floor(driver.rng() * RANKS.length)]
  }
  const wanted = Math.min(4, stacks.find((stack) => stack.rank === liftRank)?.count ?? 1)
  const count = await lift(page, liftRank, wanted)
  expect(count, `${actor.name} lifted cards to call`).toBeGreaterThan(0)
  await expect(tid(page, 'btn-call')).toBeVisible()
  await expect(tid(page, 'btn-play')).toHaveCount(0)
  await expect(tid(page, 'btn-pass')).toHaveCount(0)
  await tid(page, 'btn-call').click()
  await expect(tid(page, 'rank-option')).toHaveCount(13)
  await expect(page.locator('[data-testid="rank-option"][data-rank="joker"]')).toHaveCount(0)
  await page.locator(`[data-testid="rank-option"][data-rank="${callRank}"]`).click()
  const before = await signature(page)
  await tid(page, 'btn-confirm-call').click()
  const context = `${actor.name} calls ${count} ${PLURAL[callRank]}`
  driver.log.push(context)
  await waitForUpdate(actor, before, 'call', driver.players)
  await expectNoErrorToast(actor, context)
  if (await matchOver(driver)) return
  await expect(tid(page, 'lifted-card'), 'selection clears after call').toHaveCount(0)
  await expectAllPiles(driver, count, context)
  await expectAllRoundRank(driver, new RegExp(PLURAL[callRank], 'i'), context)
  await expectClaim(driver, actor, new RegExp(`${escapeRegExp(actor.name)}\\s*:\\s*${count}\\b`, 'i'), context)
}

async function followMove(driver: Driver, actor: Player): Promise<void> {
  const { page } = actor
  await clearSelection(page)
  const prevPile = await pileCount(page)
  const roundRank = rankFromBadge((await tid(page, 'round-rank').textContent()) ?? '')
  expect(roundRank, `${actor.name} sees a called round rank while the pile has ${prevPile} cards`).not.toBeNull()
  const canChallenge = await tid(page, 'btn-challenge').isVisible()
  const stacks = await handStacks(page)
  const own = stacks.find((stack) => stack.rank === roundRank)
  const roll = driver.rng()

  if (canChallenge && roll < 0.2) {
    await tid(page, 'btn-challenge').click()
    const before = await signature(page)
    await tid(page, 'btn-confirm-challenge').click()
    const context = `${actor.name} challenges`
    driver.log.push(context)
    await waitForUpdate(actor, before, 'challenge', driver.players)
    await expectNoErrorToast(actor, context)
    await expectAfterChallenge(driver, context)
    return
  }

  let liftRank: string | null = null
  let wanted = 0
  if (own && driver.rng() < 0.9) {
    liftRank = own.rank
    wanted = own.count
  } else if (stacks.length > 0 && driver.rng() < 0.3) {
    const pick = stacks[Math.floor(driver.rng() * stacks.length)]
    liftRank = pick.rank
    wanted = 1 + Math.floor(driver.rng() * Math.min(2, pick.count))
  }

  if (liftRank) {
    const count = await lift(page, liftRank, wanted)
    expect(count, `${actor.name} lifted cards to play`).toBeGreaterThan(0)
    await expect(tid(page, 'btn-play')).toBeVisible()
    await expect(tid(page, 'btn-call')).toHaveCount(0)
    const before = await signature(page)
    await tid(page, 'btn-play').click()
    const context = `${actor.name} plays ${count} (${liftRank} as ${roundRank})`
    driver.log.push(context)
    await waitForUpdate(actor, before, 'play', driver.players)
    await expectNoErrorToast(actor, context)
    if (await matchOver(driver)) return
    await expect(tid(page, 'lifted-card'), 'selection clears after play').toHaveCount(0)
    await expectAllPiles(driver, prevPile + count, context)
    await expectClaim(driver, actor, new RegExp(`${escapeRegExp(actor.name)}\\s*:\\s*${count}\\b`, 'i'), context)
    return
  }

  const before = await signature(page)
  await tid(page, 'btn-pass').click()
  const context = `${actor.name} passes`
  driver.log.push(context)
  await waitForUpdate(actor, before, 'pass', driver.players)
  await expectNoErrorToast(actor, context)
  if (await matchOver(driver)) return
  const nowPile = await pileCount(page)
  if (nowPile === 0) {
    await expectAllPiles(driver, 0, `${context} (round ended)`)
    await expectAllRoundRank(driver, /no call yet/i, `${context} (round ended)`)
  } else {
    expect(nowPile, `pile unchanged after ${context}`).toBe(prevPile)
    await expectAllPiles(driver, prevPile, context)
    await expectClaim(driver, actor, new RegExp(`${escapeRegExp(actor.name)}\\s*:\\s*pass`, 'i'), context)
  }
}

export async function playMoves(driver: Driver, limit: number): Promise<boolean> {
  for (let i = 0; i < limit; i += 1) {
    const turn = await findTurn(driver, 30_000)
    if (turn.kind === 'over') return true
    const actor = turn.player
    if (driver.expectToast) {
      await expect(tid(actor.page, 'turn-toast'), `turn toast for ${actor.name} on move ${driver.moves + 1}`).toBeVisible({ timeout: 3_000 })
      await expect(tid(actor.page, 'turn-toast')).toContainText(/your turn/i)
    }
    if (turn.kind === 'lead') await leadMove(driver, actor)
    else await followMove(driver, actor)
    driver.moves += 1
    driver.expectToast = true
  }
  return matchOver(driver)
}

export async function playToEnd(driver: Driver, maxMoves = 600): Promise<void> {
  const over = await playMoves(driver, maxMoves)
  if (!over) {
    throw new Error(`Match did not reach Results within ${maxMoves} moves.\nLast moves:\n${driver.log.slice(-15).join('\n')}\n${await describeTable(driver.players)}`)
  }
}

export async function expectResults(players: Player[], seats: Player[]): Promise<void> {
  for (const player of players) {
    const page = player.page
    await expect(tid(page, 'screen-results'), `${player.name} reaches Results`).toBeVisible({ timeout: 15_000 })
    await expect(tid(page, 'ranking-row'), `${player.name} sees a ranking row for every seat`).toHaveCount(seats.length)
    for (const seat of seats) {
      await expect(tid(page, 'ranking-row').filter({ hasText: seat.name }), `${player.name} sees ${seat.name} ranked once`).toHaveCount(1)
    }
    await expect(tid(page, 'ranking-row').first()).toContainText(/1/)
  }
}

export async function chooseTimer(page: Page, seconds: number): Promise<void> {
  const select = tid(page, 'select-timer')
  await expect(select).toBeEnabled()
  const options = await select.locator('option').evaluateAll((els) => els.map((el) => ({ value: (el as HTMLOptionElement).value, label: el.textContent ?? '' })))
  const match = options.find((option) => new RegExp(`\\b${seconds}\\b`).test(option.value) || new RegExp(`\\b${seconds}\\b`).test(option.label))
  expect(match, `timer option for ${seconds} in ${JSON.stringify(options)}`).toBeTruthy()
  await select.selectOption((match as { value: string }).value)
}

export async function expectHostControls(page: Page, isHost: boolean, who: string): Promise<void> {
  const select = tid(page, 'select-timer')
  if (isHost) {
    await expect(select, `${who} has the timer select as host`).toBeEnabled()
    await expect(tid(page, 'btn-kick').first(), `${who} has kick buttons as host`).toBeEnabled()
  } else {
    await expect
      .poll(async () => (await select.count()) === 0 || (await select.isDisabled()), { message: `${who} has no usable timer select as non-host` })
      .toBe(true)
    await expect
      .poll(
        async () => {
          const kicks = tid(page, 'btn-kick')
          const n = await kicks.count()
          for (let i = 0; i < n; i += 1) {
            if ((await kicks.nth(i).isVisible()) && (await kicks.nth(i).isEnabled())) return false
          }
          return true
        },
        { message: `${who} has no usable kick buttons as non-host` },
      )
      .toBe(true)
  }
}

export async function turnHolder(players: Player[], timeoutMs = 15_000): Promise<Player> {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    const states = await Promise.all(players.map((player) => pageState(player.page)))
    const holders = players.filter((_, index) => states[index].turn)
    if (!states.some((state) => state.pause !== null) && holders.length === 1) return holders[0]
    await players[0].page.waitForTimeout(100)
  }
  throw new Error(`No single turn holder within ${timeoutMs} ms.\n${await describeTable(players)}`)
}

export async function expectTurnOn(players: Player[], holder: Player): Promise<void> {
  for (const player of players) {
    if (player === holder) {
      await expect(tid(player.page, 'my-status'), `${player.name} sees their own turn`).toHaveAttribute('data-turn', 'true')
    } else {
      await expect(tid(player.page, 'my-status'), `${player.name} is not the turn holder`).toHaveAttribute('data-turn', 'false')
      await expect(player.page.locator(`[data-testid="opponent-chip"][data-player-id="${holder.id}"]`), `${player.name} sees ${holder.name}'s turn on the chip`).toHaveAttribute('data-turn', 'true')
      await expect(player.page.locator('[data-testid="opponent-chip"][data-turn="true"]'), `${player.name} sees one turn chip`).toHaveCount(1)
    }
  }
}

export async function liftedIds(page: Page): Promise<number[]> {
  return tid(page, 'lifted-card').evaluateAll((els) => els.map((el) => Number(el.getAttribute('data-card-id'))))
}

export async function cardIds(page: Page, testId: string): Promise<number[]> {
  return tid(page, testId).evaluateAll((els) => els.map((el) => Number(el.getAttribute('data-card-id'))))
}

export async function naturalStacks(page: Page): Promise<Stack[]> {
  return (await handStacks(page)).filter((stack) => stack.rank !== 'joker')
}

export async function expectPileEverywhere(players: Player[], expected: number, context: string): Promise<void> {
  for (const player of players) {
    await expect(tid(player.page, 'pile-count'), `${player.name} pile ${context}`).toHaveText(new RegExp(`(^|\\D)${expected}(\\D|$)`))
  }
}

export async function callCards(player: Player, liftRank: string, callRank: Rank, wanted: number): Promise<number[]> {
  const { page } = player
  await clearSelection(page)
  const count = await lift(page, liftRank, wanted)
  expect(count, `${player.name} lifted ${wanted} ${liftRank}`).toBe(wanted)
  const ids = await liftedIds(page)
  await tid(page, 'btn-call').click()
  await page.locator(`[data-testid="rank-option"][data-rank="${callRank}"]`).click()
  await tid(page, 'btn-confirm-call').click()
  await expect(tid(page, 'lifted-card'), `${player.name}'s selection clears after the call`).toHaveCount(0)
  return ids
}

export async function playCards(player: Player, liftRank: string, wanted: number): Promise<number[]> {
  const { page } = player
  await clearSelection(page)
  const count = await lift(page, liftRank, wanted)
  expect(count, `${player.name} lifted ${wanted} ${liftRank}`).toBe(wanted)
  const ids = await liftedIds(page)
  await tid(page, 'btn-play').click()
  await expect(tid(page, 'lifted-card'), `${player.name}'s selection clears after the play`).toHaveCount(0)
  return ids
}

export async function challengeAs(player: Player): Promise<void> {
  await expect(tid(player.page, 'btn-challenge'), `${player.name} holds the challenge right`).toBeVisible()
  await tid(player.page, 'btn-challenge').click()
  await tid(player.page, 'btn-confirm-challenge').click()
}

export async function countdownSeconds(locator: Locator): Promise<number> {
  const text = (await locator.textContent()) ?? ''
  const match = text.match(/(\d+)/)
  if (!match) throw new Error(`countdown has no number: "${text}"`)
  return Number(match[1])
}

export async function expectNoTurnActions(players: Player[], context: string): Promise<void> {
  for (const player of players) {
    for (const id of ['btn-call', 'btn-play', 'btn-pass', 'btn-challenge']) {
      await expect(tid(player.page, id), `${player.name} has no ${id} ${context}`).toHaveCount(0)
    }
  }
}

export async function expectClaimsCount(players: Player[], count: number, context: string): Promise<void> {
  for (const player of players) {
    await expect(tid(player.page, 'btn-claim-log'), `${player.name} claim count ${context}`).toContainText(new RegExp(`\\(${count}\\)`))
  }
}

export async function waitToastsGone(players: Player[]): Promise<void> {
  for (const player of players) {
    await expect(tid(player.page, 'turn-toast'), `${player.name}'s earlier turn toast fades`).toHaveCount(0, { timeout: 8_000 })
  }
}

export async function startWithTimer(host: Player, players: Player[], seconds: number): Promise<void> {
  await chooseTimer(host.page, seconds)
  for (const player of players) {
    const select = tid(player.page, 'select-timer')
    if ((await select.count()) > 0) await expect(select, `${player.name} sees the ${seconds} s timer`).toHaveValue(new RegExp(String(seconds)))
    else await expect(tid(player.page, 'screen-lobby'), `${player.name} sees the ${seconds} s timer`).toContainText(new RegExp(`(^|\\D)${seconds}(\\D|$)`))
  }
  await startMatch(host, players)
}
