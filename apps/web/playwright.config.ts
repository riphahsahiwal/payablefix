import { defineConfig, devices } from '@playwright/test';
import path from 'node:path';

const repoRoot = path.resolve(__dirname, '..', '..');
const trialBrowser = process.env.TRIAL_BROWSER;
if (trialBrowser && !['msedge', 'firefox', 'webkit'].includes(trialBrowser)) {
  throw new Error('Unsupported trial browser');
}

export default defineConfig({
  testDir: './e2e',
  globalSetup: './e2e/global.setup.ts',
  fullyParallel: false,
  workers: 1, // specs share one seeded tenant DB; run serially
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  // Long journeys (upload -> exception -> approve -> ERP post) cross many
  // dev-server page loads; on this small VM each load takes seconds.
  timeout: 120_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: {
    // Waits for BOTH the API (:8000) and the web app (:3000) before
    // Playwright starts tests; `make dev` alone only proves :3000.
    command: 'bash scripts/e2e-servers.sh',
    cwd: repoRoot,
    url: 'http://localhost:3000',
    reuseExistingServer: true,
    timeout: 180_000,
  },
  projects: trialBrowser ? [{
    name: trialBrowser,
    testMatch: /evaluation\.spec\.ts/,
    use: trialBrowser === 'msedge'
      ? { browserName: 'chromium', channel: 'msedge' }
      : { browserName: trialBrowser === 'firefox' ? 'firefox' : 'webkit' },
  }] : [
    { name: 'setup', testMatch: /auth\.setup\.ts/ },
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
      dependencies: ['setup'],
      // login.spec.ts logs in through the UI itself and runs under
      // chromium-nosetup instead; keeping it out of this project
      // avoids running it twice.
      testIgnore: /login\.spec\.ts/,
    },
    {
      // login.spec.ts needs no saved session: it signs in through
      // the UI. Running it WITHOUT the setup project keeps the 3
      // setup logins out of its 60s window. The API rate-limits
      // logins at 5 per 60s per IP (failed attempts included), so
      // setup (3) + this spec's own 5 UI logins tripped the limit
      // in CI run 3; the spec's own 5 fit exactly. The retry in
      // e2e/helpers.ts login() stays as a safety net for variance.
      name: 'chromium-nosetup',
      testMatch: /login\.spec\.ts/,
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
