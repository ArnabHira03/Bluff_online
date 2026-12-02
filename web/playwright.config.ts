import { mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { defineConfig, devices } from '@playwright/test'

function freshDatabaseDir(): string {
  const existing = process.env.BLUFF_E2E_DB_DIR
  if (existing) return existing
  const created = mkdtempSync(join(tmpdir(), 'bluff-e2e-'))
  process.env.BLUFF_E2E_DB_DIR = created
  return created
}

const databaseDir = freshDatabaseDir()
const database = join(databaseDir, 'bluff.db')

const backendPort = process.env.BLUFF_E2E_BACKEND_PORT ?? '8010'
const webPort = process.env.BLUFF_E2E_WEB_PORT ?? '5190'

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  fullyParallel: false,
  retries: 0,
  timeout: 480_000,
  expect: { timeout: 8_000 },
  reporter: [['list']],
  globalTeardown: './e2e/global-teardown.ts',
  use: {
    baseURL: `http://127.0.0.1:${webPort}`,
    trace: 'retain-on-failure',
    actionTimeout: 10_000,
  },
  projects: [
    {
      name: 'pixel-7',
      use: { ...devices['Pixel 7'] },
    },
  ],
  webServer: [
    {
      command: 'uv run bluff',
      cwd: '..',
      env: { BLUFF_PORT: backendPort, BLUFF_DB: database },
      url: `http://127.0.0.1:${backendPort}/api/health`,
      reuseExistingServer: false,
      timeout: 60_000,
      stdout: 'ignore',
      stderr: 'ignore',
    },
    {
      command: `npm run dev -- --port ${webPort} --strictPort --host 127.0.0.1`,
      env: { BLUFF_PORT: backendPort },
      url: `http://127.0.0.1:${webPort}`,
      reuseExistingServer: false,
      timeout: 60_000,
      stdout: 'ignore',
      stderr: 'pipe',
    },
  ],
})
