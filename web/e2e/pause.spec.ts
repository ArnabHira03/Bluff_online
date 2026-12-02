import { expect, test } from '@playwright/test'
import {
  callCards,
  cardIds,
  challengeAs,
  closePlayers,
  countdownSeconds,
  describeTable,
  escapeRegExp,
  expectClaimLog,
  expectClaimsCount,
  expectNoTurnActions,
  expectPileEverywhere,
  expectTurnOn,
  handSignature,
  naturalStacks,
  playCards,
  roomFromUrl,
  setupRoom,
  startMatch,
  startWithTimer,
  tapReview,
  tid,
  turnHolder,
  waitToastsGone,
  type Player,
  type Rank,
} from './support'

let open: Player[] = []

test.afterEach(async () => {
  await closePlayers(open)
  open = []
})

async function expectReveal(
  players: Player[],
  expected: { success: boolean; challenger: Player; placer: Player; taker: Player; cards: number[] },
): Promise<void> {
  const verdict = expected.success ? 'Bluff caught!' : 'Truth!'
  for (const player of players) {
    const reveal = tid(player.page, 'reveal')
    await expect(reveal, `${player.name} sees the reveal`).toBeVisible()
    await expect(reveal).toHaveAttribute('data-success', String(expected.success))
    await expect(tid(player.page, 'reveal-verdict'), `${player.name} sees the verdict`).toHaveText(verdict)
    await expect(reveal).toContainText(`${expected.challenger.name} challenged ${expected.placer.name}`)
    await expect(tid(player.page, 'reveal-taker'), `${player.name} sees who takes the pile`).toHaveText(`${expected.taker.name} takes the pile`)
    expect(await cardIds(player.page, 'reveal-card'), `${player.name} sees the challenged cards face up`).toEqual(expected.cards)
    await expect(reveal.getByTestId('pause-countdown')).toHaveText(/^[0-3]s$/)
  }
}

async function expectReview(players: Player[], reviewer: Player, cards: number[]): Promise<void> {
  await expect(tid(reviewer.page, 'pile-review'), `${reviewer.name} sees the pile review`).toBeVisible()
  await expect(tid(reviewer.page, 'pile-review')).toContainText('Your pile review')
  expect(await cardIds(reviewer.page, 'review-card'), `${reviewer.name} reviews the pile in play order`).toEqual(cards)
  await expect(tid(reviewer.page, 'review-banner')).toHaveCount(0)
  for (const player of players) {
    if (player === reviewer) continue
    await expect(tid(player.page, 'reveal'), `${player.name} no longer sees the reveal`).toHaveCount(0)
    await expect(tid(player.page, 'pile-review'), `${player.name} has no pile review`).toHaveCount(0)
    await expect(tid(player.page, 'review-card')).toHaveCount(0)
    await expect(tid(player.page, 'review-banner'), `${player.name} sees the review banner`).toContainText(`${reviewer.name} is reviewing the pile`)
  }
}

async function expectPauseOver(players: Player[], lead: Player, toast = true): Promise<void> {
  for (const player of players) {
    for (const id of ['reveal', 'pile-review', 'review-banner']) {
      await expect(tid(player.page, id), `${player.name} has no ${id} after the pause`).toHaveCount(0)
    }
  }
  await expectClaimsCount(players, 0, 'after the pause')
  await expectPileEverywhere(players, 0, 'after the pause')
  if (toast) await expect(tid(lead.page, 'turn-toast'), `${lead.name} gets the turn toast as the new lead`).toBeVisible()
  await expectTurnOn(players, lead)
  for (const player of players) await expect(tid(player.page, 'round-rank')).toHaveText(/no call yet/i)
}

async function truthfulCall(lead: Player): Promise<{ rank: Rank; ids: number[] }> {
  const stacks = await naturalStacks(lead.page)
  expect(stacks.length, `${lead.name} holds a natural card`).toBeGreaterThan(0)
  stacks.sort((a, b) => b.count - a.count)
  const rank = stacks[0].rank as Rank
  const ids = await callCards(lead, rank, rank, 1)
  return { rank, ids }
}

test('a challenge pauses for the reveal and the pile review, both ways', async ({ browser }) => {
  const { players } = await setupRoom(browser, ['Lena', 'Milo', 'Nora'])
  open = players
  await startMatch(players[0], players)

  const lead = await turnHolder(players)
  await expect(tid(lead.page, 'turn-toast')).toBeVisible()
  await expectTurnOn(players, lead)

  const first = await truthfulCall(lead)
  await expectPileEverywhere(players, 1, 'after the call')
  const placer = await turnHolder(players)
  expect(placer).not.toBe(lead)
  const bluffStack = (await naturalStacks(placer.page)).find((stack) => stack.rank !== first.rank)
  expect(bluffStack, `${placer.name} holds a card that is not ${first.rank}`).toBeTruthy()
  const bluffIds = await playCards(placer, (bluffStack as { rank: string }).rank, 1)
  await expectPileEverywhere(players, 2, 'after the bluff')
  const challenger = await turnHolder(players)
  expect([lead, placer]).not.toContain(challenger)

  await test.step('successful challenge', async () => {
    await challengeAs(challenger)
    await expectReveal(players, { success: true, challenger, placer, taker: placer, cards: bluffIds })
    await expectNoTurnActions(players, 'during the reveal')
    await expectClaimsCount(players, 2, 'during the reveal')
    await expectReview(players, placer, [...first.ids, ...bluffIds])
    await expectNoTurnActions(players, 'during the review')
    await waitToastsGone(players)
    await tapReview(placer.page)
    await expectPauseOver(players, placer)
  })

  await test.step('failed challenge, review runs out on its own', async () => {
    const second = await truthfulCall(placer)
    await expectPileEverywhere(players, 1, 'after the second call')
    const doubter = await turnHolder(players)
    expect(doubter).toBe(challenger)
    await challengeAs(doubter)
    await expectReveal(players, { success: false, challenger: doubter, placer, taker: doubter, cards: second.ids })
    await expectNoTurnActions(players, 'during the second reveal')
    await expect(tid(doubter.page, 'pile-review')).toBeVisible({ timeout: 6_000 })
    const shownAt = Date.now()
    await expectReview(players, doubter, second.ids)
    const left = await countdownSeconds(tid(doubter.page, 'pile-review').getByTestId('pause-countdown'))
    expect(left, 'review countdown starts near 10 s').toBeGreaterThanOrEqual(8)
    expect(left).toBeLessThanOrEqual(10)
    await expect(tid(doubter.page, 'pile-review'), 'review ends on its own').toHaveCount(0, { timeout: 14_000 })
    const lasted = Date.now() - shownAt
    expect(lasted, 'review lasted about 10 s').toBeGreaterThan(8_000)
    expect(lasted).toBeLessThan(13_000)
    await expectPauseOver(players, doubter)
  })
})

test('the turn timer counts down, times out a call and a pass, and pauses for a reveal', async ({ browser }) => {
  const { players } = await setupRoom(browser, ['Omar', 'Pia', 'Quin'])
  open = players
  await startWithTimer(players[0], players, 15)

  const lead = await turnHolder(players)
  await test.step('countdown on the first lead', async () => {
    for (const player of players) {
      const countdown = tid(player.page, 'turn-countdown')
      await expect(countdown, `${player.name} sees one turn countdown`).toHaveCount(1)
      await expect(countdown).toHaveAttribute('data-player-id', lead.id)
    }
    await expect(tid(lead.page, 'my-status').getByTestId('turn-countdown')).toBeVisible()
    const start = await countdownSeconds(tid(lead.page, 'turn-countdown'))
    expect(start).toBeGreaterThanOrEqual(11)
    expect(start).toBeLessThanOrEqual(15)
    await lead.page.waitForTimeout(2_500)
    for (const player of players) {
      await expect.poll(() => countdownSeconds(tid(player.page, 'turn-countdown')), { message: `${player.name}'s countdown goes down` }).toBeLessThan(start)
    }
    await expect(tid(lead.page, 'turn-countdown'), 'countdown turns red below 5 s').toHaveClass(/text-red-600/, { timeout: 15_000 })
  })

  await test.step('lead times out with a one-card call', async () => {
    for (const player of players) {
      await expect(tid(player.page, 'pile-count'), `${player.name} pile after the lead timed out`).toHaveText(/(^|\D)1(\D|$)/, { timeout: 10_000 })
    }
    const observer = players.find((p) => p !== lead) as Player
    await expectClaimLog(observer.page, new RegExp(`${escapeRegExp(lead.name)}: 1 \\S+ \\(call\\) \\(timed out\\)`), 'timed-out call in the claim log')
  })

  const follower = await turnHolder(players)
  expect(follower).not.toBe(lead)
  await test.step('follower times out with a pass', async () => {
    for (const player of players) await expect(tid(player.page, 'turn-countdown')).toHaveAttribute('data-player-id', follower.id)
    expect(await countdownSeconds(tid(follower.page, 'turn-countdown'))).toBeGreaterThanOrEqual(12)
    const observer = players.find((p) => p !== follower) as Player
    await expect(tid(observer.page, 'turn-countdown'), 'turn moves on after the pass timeout').not.toHaveAttribute('data-player-id', follower.id, { timeout: 20_000 })
    await expectClaimLog(observer.page, new RegExp(`${escapeRegExp(follower.name)}: pass \\(timed out\\)`), 'timed-out pass in the claim log')
    await expectPileEverywhere(players, 1, 'after the pass timed out')
  })

  const third = await turnHolder(players)
  expect([lead, follower]).not.toContain(third)
  await test.step('countdown hidden during the reveal, restarts for the new lead', async () => {
    const stacks = await naturalStacks(third.page)
    await playCards(third, stacks[0].rank, 1)
    await expectPileEverywhere(players, 2, 'after the third play')
    const challenger = await turnHolder(players)
    expect(challenger).toBe(lead)
    await challengeAs(challenger)
    for (const player of players) {
      await expect(tid(player.page, 'reveal'), `${player.name} sees the reveal`).toBeVisible()
      await expect(tid(player.page, 'turn-countdown'), `${player.name} has no turn countdown during the reveal`).toHaveCount(0)
    }
    const taker = (await tid(lead.page, 'reveal').getAttribute('data-success')) === 'true' ? third : lead
    await expect(tid(taker.page, 'pile-review')).toBeVisible({ timeout: 6_000 })
    for (const player of players) await expect(tid(player.page, 'turn-countdown'), `${player.name} has no turn countdown during the review`).toHaveCount(0)
    await tapReview(taker.page)
    const newLead = await turnHolder(players)
    expect(newLead, 'the player left of the previous lead leads next').toBe(follower)
    for (const player of players) {
      await expect(tid(player.page, 'turn-countdown'), `${player.name} sees the new lead's countdown`).toHaveAttribute('data-player-id', newLead.id)
    }
    expect(await countdownSeconds(tid(newLead.page, 'turn-countdown')), 'a full turn after the pause').toBeGreaterThanOrEqual(13)
  })
})

test('the pile taker sees the review again in a new tab, and a reload ends it for everyone', async ({ browser }) => {
  const { code, players } = await setupRoom(browser, ['Rosa', 'Sami', 'Tara'])
  open = players
  await startMatch(players[0], players)

  const lead = await turnHolder(players)
  const call = await truthfulCall(lead)
  const taker = await turnHolder(players)
  const third = players.find((p) => p !== lead && p !== taker) as Player

  await test.step('new tab during the review', async () => {
    await challengeAs(taker)
    await expectReveal(players, { success: false, challenger: taker, placer: lead, taker, cards: call.ids })
    await expect(tid(taker.page, 'pile-review')).toBeVisible({ timeout: 6_000 })
    await expectReview(players, taker, call.ids)

    const oldPage = taker.page
    await oldPage.waitForTimeout(1_500)
    const before = await countdownSeconds(tid(oldPage, 'pile-review').getByTestId('pause-countdown'))
    const tab = await taker.context.newPage()
    await tab.goto(`/?room=${code}`)
    taker.page = tab
    await expect(tid(oldPage, 'status-banner'), 'the old tab is replaced').toContainText(/another tab/i)
    await expect(tid(tab, 'pile-review'), 'the review is back in the new tab').toBeVisible()
    expect(await cardIds(tab, 'review-card'), 'same review cards in the new tab').toEqual(call.ids)
    const left = await countdownSeconds(tid(tab, 'pile-review').getByTestId('pause-countdown'))
    expect(left, 'the review keeps its own clock').toBeLessThanOrEqual(before)
    for (const player of [lead, third]) {
      await expect(tid(player.page, 'review-banner'), `${player.name} still sees the banner`).toContainText(`${taker.name} is reviewing the pile`)
    }
    await oldPage.close()
    await tapReview(tab)
    await expectPauseOver(players, taker, true)
  })

  await test.step('reload during the review', async () => {
    const second = await truthfulCall(taker)
    const doubter = await turnHolder(players)
    expect(doubter).toBe(third)
    await challengeAs(doubter)
    await expectReveal(players, { success: false, challenger: doubter, placer: taker, taker: doubter, cards: second.ids })
    await expect(tid(doubter.page, 'pile-review')).toBeVisible({ timeout: 6_000 })
    await expectReview(players, doubter, second.ids)
    const reloadedAt = Date.now()
    await doubter.page.reload()
    for (const player of [lead, taker]) {
      await expect(tid(player.page, 'review-banner'), `${player.name}'s banner goes when the reviewer drops`).toHaveCount(0, { timeout: 6_000 })
    }
    expect(Date.now() - reloadedAt, 'the review ended before its 10 s ran out').toBeLessThan(8_000)
    await expect(tid(doubter.page, 'screen-game'), `${doubter.name} is back on the game screen`).toBeVisible()
    expect(roomFromUrl(doubter.page)).toBe(code)
    await expectPauseOver(players, doubter, false)
    const next = await truthfulCall(doubter)
    expect(next.ids.length).toBe(1)
    await expectPileEverywhere(players, 1, 'after the next call')
  })
})

test('a disconnected turn holder times out and the match goes on', async ({ browser }) => {
  const { code, players } = await setupRoom(browser, ['Uma', 'Vik', 'Wen'])
  open = players
  await startWithTimer(players[0], players, 15)

  const lead = await turnHolder(players)
  await truthfulCall(lead)
  await expectPileEverywhere(players, 1, 'after the call')
  const absent = await turnHolder(players)
  const present = players.filter((p) => p !== absent)
  const handBefore = await handSignature(absent.page)

  await absent.page.goto('about:blank')
  for (const player of present) {
    const chip = player.page.locator(`[data-testid="opponent-chip"][data-player-id="${absent.id}"]`)
    await expect(chip, `${player.name} sees ${absent.name} offline`).toContainText(/offline/i)
    await expect(chip).toHaveAttribute('data-turn', 'true')
    await expect(chip.getByTestId('turn-countdown'), `${player.name} sees ${absent.name}'s countdown keep running`).toBeVisible()
  }

  const next = await turnHolder(present, 22_000).catch(async (err: unknown) => {
    throw new Error(`${String(err)}\n${await describeTable(players)}`)
  })
  expect(next).not.toBe(absent)
  expect(next).not.toBe(lead)
  await expectClaimLog(next.page, new RegExp(`${escapeRegExp(absent.name)}: pass \\(timed out\\)`), 'offline pass timed out')
  const stacks = await naturalStacks(next.page)
  await playCards(next, stacks[0].rank, 1)
  await expectPileEverywhere(present, 2, 'after the play past the offline player')

  await absent.page.goto(`/?room=${code}`)
  await expect(tid(absent.page, 'screen-game'), `${absent.name} comes back to the game`).toBeVisible()
  await expect.poll(() => handSignature(absent.page), { message: 'hand unchanged by a timed-out pass' }).toEqual(handBefore)
  await expectPileEverywhere(players, 2, 'after the reconnect')
  for (const player of present) {
    await expect(player.page.locator(`[data-testid="opponent-chip"][data-player-id="${absent.id}"]`)).not.toContainText(/offline/i)
  }
  const after = await turnHolder(players)
  expect(after).toBe(lead)
  await tid(lead.page, 'btn-pass').click()
  const again = await turnHolder(players)
  expect(again).toBe(absent)
  await expect(tid(absent.page, 'btn-pass'), `${absent.name} can act again`).toBeVisible()
})
