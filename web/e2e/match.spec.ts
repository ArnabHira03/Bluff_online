import { expect, test } from '@playwright/test'
import {
  clearSelection,
  closePlayers,
  expectMembers,
  expectOpponents,
  expectResults,
  handSignature,
  newDriver,
  playMoves,
  playToEnd,
  roomFromUrl,
  seatId,
  setupRoom,
  startMatch,
  tid,
  type Player,
} from './support'

let open: Player[] = []

test.afterEach(async () => {
  await closePlayers(open)
  open = []
})

test('four players play a full match to Results and rematch back to the Lobby', async ({ browser }) => {
  const { players } = await setupRoom(browser, ['Asha', 'Ravi', 'Mina', 'Tomas'])
  open = players
  const [host, ...guests] = players

  await startMatch(host, players)
  await expectOpponents(players, players)
  for (const player of players) {
    await expect(tid(player.page, 'round-rank')).toHaveText(/no call yet/i)
    await expect(tid(player.page, 'pile-count')).toHaveText(/(^|\D)0(\D|$)/)
    await expect(tid(player.page, 'hand-stack').first()).toBeVisible()
  }

  const driver = newDriver(players, 1234)
  await test.step('play to the end', async () => {
    await playToEnd(driver)
  })
  test.info().annotations.push({ type: 'moves', description: String(driver.moves) })

  await expectResults(players, players)

  await test.step('rematch', async () => {
    for (const guest of guests) {
      await expect
        .poll(async () => {
          const button = tid(guest.page, 'btn-rematch')
          return (await button.count()) === 0 || !(await button.isVisible()) || (await button.isDisabled())
        }, { message: `${guest.name} cannot rematch as a non-host` })
        .toBe(true)
    }
    await expect(tid(host.page, 'btn-rematch')).toBeEnabled()
    await tid(host.page, 'btn-rematch').click()
    for (const player of players) await expect(tid(player.page, 'screen-lobby'), `${player.name} back in the Lobby`).toBeVisible()
    await expectMembers(players, players)
  })
})

test('a player who reloads mid-match reconnects to the same seat and hand', async ({ browser }) => {
  const { code, players } = await setupRoom(browser, ['Bina', 'Chen', 'Dara'])
  open = players
  const [host] = players
  await startMatch(host, players)

  const driver = newDriver(players, 42)
  const over = await playMoves(driver, 4)
  expect(over, 'match still running after 4 moves').toBe(false)

  const reloaded = players[1]
  await clearSelection(reloaded.page)
  const handBefore = await handSignature(reloaded.page)
  expect(handBefore.length).toBeGreaterThan(0)
  const pileBefore = await tid(reloaded.page, 'pile-count').textContent()

  await reloaded.page.reload()
  await expect(tid(reloaded.page, 'screen-game'), 'reloaded player lands back on the game screen').toBeVisible()
  expect(roomFromUrl(reloaded.page)).toBe(code)
  expect(await seatId(reloaded.page, code)).toBe(reloaded.id)
  await expect.poll(() => handSignature(reloaded.page), { message: 'same hand after reload' }).toEqual(handBefore)
  await expect(tid(reloaded.page, 'pile-count')).toHaveText(pileBefore ?? '')
  await expectOpponents([reloaded], players)
  for (const other of players.filter((p) => p !== reloaded)) {
    await expect(other.page.locator(`[data-testid="opponent-chip"][data-player-id="${reloaded.id}"]`)).toContainText(reloaded.name)
  }

  driver.expectToast = false
  await playToEnd(driver)
  await expectResults(players, players)
})

test('leaving mid-match with confirmation returns the player Home and shows them as a leaver', async ({ browser }) => {
  const { players } = await setupRoom(browser, ['Elif', 'Femi', 'Gita', 'Hugo'])
  open = players
  const [host] = players
  await startMatch(host, players)

  const driver = newDriver(players, 7)
  const over = await playMoves(driver, 2)
  expect(over, 'match still running after 2 moves').toBe(false)

  const leaver = players[3]
  const stayers = players.filter((p) => p !== leaver)
  await clearSelection(leaver.page)
  await tid(leaver.page, 'btn-leave').click()
  await expect(tid(leaver.page, 'btn-confirm-leave'), 'leave asks for confirmation').toBeVisible()
  await expect(tid(leaver.page, 'screen-game')).toBeVisible()
  await tid(leaver.page, 'btn-confirm-leave').click()
  await expect(tid(leaver.page, 'screen-home'), 'leaver returns Home').toBeVisible()
  await expect.poll(() => roomFromUrl(leaver.page), { message: 'room cleared from the URL' }).toBeNull()

  for (const stayer of stayers) {
    const chip = stayer.page.locator(`[data-testid="opponent-chip"][data-player-id="${leaver.id}"]`)
    await expect(chip, `${stayer.name} still sees ${leaver.name}'s chip`).toBeVisible()
    await expect(chip, `${stayer.name} sees ${leaver.name} as left`).toContainText(/left/i)
  }

  driver.players = stayers
  driver.expectToast = false
  await playToEnd(driver)
  await expectResults(stayers, players)
  for (const stayer of stayers) {
    await expect(tid(stayer.page, 'ranking-row').filter({ hasText: leaver.name })).toContainText(/leaver|left/i)
  }
})
