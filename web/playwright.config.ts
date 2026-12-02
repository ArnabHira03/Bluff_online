import { defineConfig, devices } from '@playwright/test'

const backendPort = process.env.BLUFF_E2E_BACKEND_PORT ?? '8010'
const webPort = process.env.BLUFF_E2E_WEB_PORT ?? '5190'

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  fullyParallel: false,
  retries: 0,
  timeout: 300_000,
  expect: { timeout: 8_000 },
  reporter: [['list']],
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
      env: { BLUFF_PORT: backendPort },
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
