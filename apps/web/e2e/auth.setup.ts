import { test as setup } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const AUTH_DIR = path.resolve(__dirname, '.auth');
const API = 'http://localhost:8000/api/v1';

const ROLES = {
  clerk: 'clerk@demo.test',
  approver: 'approver@demo.test',
  viewer: 'viewer@demo.test',
} as const;

/**
 * Log in once per role via the API and save the cookie state.
 * The API rate-limits login attempts (5 per 60s per IP), so the suite
 * must NOT log in from the UI in every test — one POST per role here,
 * then every test reuses the saved session. The UI login journey itself
 * is covered separately in login.spec.ts.
 */
setup('authenticate roles', async ({ request }) => {
  fs.mkdirSync(AUTH_DIR, { recursive: true });
  for (const [role, email] of Object.entries(ROLES)) {
    const res = await request.post(`${API}/auth/login`, {
      data: { email, password: 'demo1234' },
    });
    if (!res.ok()) {
      throw new Error(`auth.setup: login failed for ${email}: ${res.status()}`);
    }
    const { access_token } = await res.json();
    // Build a storageState with the ap_token cookie the app reads.
    const state = {
      cookies: [
        {
          name: 'ap_token',
          value: access_token,
          url: 'http://localhost:3000',
        },
      ],
      origins: [],
    };
    fs.writeFileSync(path.join(AUTH_DIR, `${role}.json`), JSON.stringify(state));
  }
});
