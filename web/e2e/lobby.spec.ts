import { expect, test, type WebSocketRoute } from '@playwright/test'
import {
  chooseTimer,
  closePlayers,
  expectHostControls,
  expectMembers,
  openPlayer,
  roomFromUrl,
  seatId,
  setupRoom,
  tid,
  type Player,
} from './support'

let open: Player[] = []

test.afterEach(async () => {
  await closePlayers(open)
  open = []
})

test('lobby: timer setting reaches everyone, kick sends the player Home, host leave moves host', async ({ browser }) => {
  const { code, players } = await setupRoom(browser, ['Hana', 'Ivo', 'Juno', 'Kai'])
  open = players
  const [hana, ivo, juno, kai] = players

  await expect(tid(hana.page, 'btn-start')).toBeEnabled()
  await expectHostControls(hana.page, true, hana.name)
  for (const guest of [ivo, juno, kai]) await expectHostControls(guest.page, false, guest.name)

  await test.step('timer setting', async () => {
    await chooseTimer(hana.page, 30)
    await expect(tid(hana.page, 'select-timer')).toHaveAttribute('data-value', '30')
    for (const guest of [ivo, juno, kai]) {
      const select = tid(guest.page, 'select-timer')
      if ((await select.count()) > 0) await expect(select, `${guest.name} sees the 30 s timer`).toHaveAttribute('data-value', '30')
      else await expect(tid(guest.page, 'screen-lobby'), `${guest.name} sees the 30 s timer`).toContainText(/(^|\D)30(\D|$)/)
    }
  })

  await test.step('kick', async () => {
    await hana.page.locator(`[data-testid="btn-kick"][data-player-id="${kai.id}"]`).click()
    await expect(tid(kai.page, 'screen-home'), 'kicked player returns Home').toBeVisible()
    await expect.poll(() => roomFromUrl(kai.page), { message: 'room cleared from the kicked URL' }).toBeNull()
    expect(await seatId(kai.page, code), 'kicked seat forgotten').toBe('')
    await expectMembers([hana, ivo, juno], [hana, ivo, juno])
    await kai.page.reload()
    await expect(tid(kai.page, 'screen-home'), 'kicked player stays Home after reload').toBeVisible()
  })

  await test.step('host leave', async () => {
    await tid(hana.page, 'btn-leave-room').click()
    await expect(tid(hana.page, 'screen-home'), 'leaving host returns Home').toBeVisible()
    expect(await seatId(hana.page, code), 'left seat forgotten').toBe('')
    await expectMembers([ivo, juno], [ivo, juno])
    await expectHostControls(ivo.page, true, ivo.name)
    await expectHostControls(juno.page, false, juno.name)
    await expect(tid(ivo.page, 'select-timer'), 'settings kept after host change').toHaveAttribute('data-value', '30')
    await expect(tid(ivo.page, 'btn-start'), 'Start disabled with 2 members').toBeDisabled()
  })
})

test('Home shows REST errors inline and the server error toast appears for a stale Start', async ({ browser }) => {
  const gate: { paused: boolean; queue: (string | Buffer)[]; client: WebSocketRoute | null } = { paused: false, queue: [], client: null }

  const { code, players } = await setupRoom(browser, ['Lena', 'Milo', 'Nora'], async ([host]) => {
    await host.page.routeWebSocket(/\/ws\//, (ws) => {
      const server = ws.connectToServer()
      ws.onMessage((message) => server.send(message))
      server.onMessage((message) => {
        if (gate.paused) gate.queue.push(message)
        else ws.send(message)
      })
      gate.client = ws
    })
  })
  open = players
  const [lena, milo, nora] = players

  await test.step('REST errors inline on Home', async () => {
    const stranger = await openPlayer(browser, 'Milo')
    open.push(stranger)
    await stranger.page.goto('/')
    await tid(stranger.page, 'input-nickname').fill('milo')
    await tid(stranger.page, 'input-code').fill(code)
    await tid(stranger.page, 'btn-join').click()
    await expect(tid(stranger.page, 'screen-home')).toContainText('nickname taken')
    await expect(tid(stranger.page, 'screen-lobby')).toHaveCount(0)

    const missing = code === 'ZZZZ' ? 'YYYY' : 'ZZZZ'
    await tid(stranger.page, 'input-nickname').fill('Stranger')
    await tid(stranger.page, 'input-code').fill(missing)
    await tid(stranger.page, 'btn-join').click()
    await expect(tid(stranger.page, 'screen-home')).toContainText('room not found')
  })

  await test.step('stale Start shows the server error', async () => {
    await expect(tid(lena.page, 'btn-start')).toBeEnabled()
    expect(gate.client, 'host socket routed').not.toBeNull()
    gate.paused = true
    await tid(nora.page, 'btn-leave-room').click()
    await expect(tid(nora.page, 'screen-home')).toBeVisible()
    await expect(tid(milo.page, 'member')).toHaveCount(2)
    await expect(tid(lena.page, 'member'), 'host view is stale while its socket is held').toHaveCount(3)
    await expect(tid(lena.page, 'btn-start')).toBeEnabled()
    await tid(lena.page, 'btn-start').click()
    await expect.poll(() => gate.queue.length, { message: 'server replied to the stale Start' }).toBeGreaterThan(1)
    gate.paused = false
    for (const message of gate.queue.splice(0)) gate.client?.send(message)

    await expect(tid(lena.page, 'error-toast'), 'error toast with the server message').toBeVisible()
    await expect(tid(lena.page, 'error-toast')).toContainText('need 3 to 12 players')
    await expect(tid(lena.page, 'screen-lobby')).toBeVisible()
    await expect(tid(lena.page, 'member')).toHaveCount(2)
    await expect(tid(lena.page, 'btn-start')).toBeDisabled()
    await expect(tid(lena.page, 'error-toast'), 'error toast goes away after a few seconds').toBeHidden({ timeout: 8_000 })
  })
})
