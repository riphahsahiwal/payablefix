import { expect, test } from '@playwright/test';
import { APPROVER, CLERK, VIEWER, login, logout } from './helpers';

test('early typing survives the first interactive render', async ({ page }) => {
  let resume!: () => void;
  const paused = new Promise<void>(resolve => { resume = resolve; });
  let scripts = 0;
  await page.route('**/_next/static/**/*.js*', async route => {
    scripts += 1;
    await paused;
    await route.continue();
  });
  const email = page.getByLabel('Email', { exact: true });
  const password = page.getByLabel('Password', { exact: true });
  try {
    await page.goto('/login', { waitUntil: 'commit' });
    await expect(email).toBeVisible();
    await expect.poll(() => scripts).toBeGreaterThan(0);
    await email.fill('member@demo.test');
    await password.fill('synthetic');
  } finally {
    resume();
  }
  await page.waitForLoadState('load');
  await page.getByRole('button', { name: 'Show password' }).click();
  await expect(page.getByRole('button', { name: 'Hide password' })).toBeVisible();
  await expect(email).toHaveValue('member@demo.test');
  await expect(password).toHaveValue('synthetic');
});

test('host markup does not break hydration or cover mobile entry controls', async ({ page }) => {
  const errors: string[] = [];
  const record = (message: string) => {
    if (/hydration|did not match|error #418/i.test(message)) errors.push(message.slice(0, 100));
  };
  page.on('pageerror', error => record(error.message));
  page.on('console', msg => { if (msg.type() === 'error') record(msg.text()); });
  await page.setViewportSize({ width: 320, height: 568 });
  await page.route('**/login', async route => {
    const response = await route.fetch();
    const html = await response.text();
    const body = html.replace(/<meta charset="utf-8"\s*\/?>/i, '$&\n<!-- host comment -->');
    expect(body).not.toBe(html);
    await route.fulfill({ response, body });
  });
  await page.goto('/login');
  await expect(page.getByRole('button', { name: 'Show password' })).toBeVisible();
  await page.getByRole('button', { name: 'Show password' }).click();
  await expect(page.getByRole('button', { name: 'Hide password' })).toBeVisible();
  expect(errors).toEqual([]);
  await page.evaluate(() => {
    const badge = document.createElement('iframe');
    badge.id = 'nl-badge-frame';
    badge.title = 'Test hosting badge';
    badge.style.cssText = 'position:fixed;right:0;bottom:0;width:197px;height:64px;border:0;z-index:9999';
    document.body.appendChild(badge);
  });
  const link = page.getByRole('link', { name: 'Redeem invite' });
  await expect(link).toBeVisible();
  expect(await link.evaluate(el => el.getClientRects().length)).toBe(1);
  expect(await link.evaluate(el => el.getBoundingClientRect().height)).toBeGreaterThanOrEqual(44);
  await link.click();
  await expect(page.getByLabel('Invite code')).toBeVisible();
  const badge = page.locator('#nl-badge-frame');
  await expect(badge).toBeVisible();
  for (const size of [{ width: 320, height: 568 }, { width: 390, height: 844 }]) {
    await page.setViewportSize(size);
    for (const item of await page.locator('form input, form button, form a').all()) {
      await item.focus();
      await item.scrollIntoViewIfNeeded();
      await expect.poll(async () => (await item.evaluate(el => el.getBoundingClientRect().bottom)))
        .toBeLessThanOrEqual(await badge.evaluate(el => el.getBoundingClientRect().top));
    }
  }
  expect(errors).toEqual([]);
});

test('clerk can sign in and reaches the dashboard', async ({ page }) => {
  await login(page, CLERK);
  await expect(page.getByText('clerk@demo.test')).toBeVisible();
});

test('wrong password shows an error and stays on login', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(CLERK.email);
  // Exact: the show/hide password toggle is also labelled "*password".
  await page.getByLabel('Password', { exact: true }).fill('wrong-password');
  await page.getByRole('button', { name: /sign in/i }).click();
  await expect(page.getByRole('alert')).toBeVisible();
  await expect(page).toHaveURL(/\/login/);
});

test('approver and viewer can sign in', async ({ page }) => {
  await login(page, APPROVER);
  await logout(page);
  await login(page, VIEWER);
});

test('signed-out user is redirected to login', async ({ page }) => {
  await page.goto('/invoices');
  await expect(page).toHaveURL(/\/login/);
});

test('sign out returns to the login page', async ({ page }) => {
  await login(page, CLERK);
  await logout(page);
  // Refresh behaviour (F3): the signed-out session must not come
  // back on reload, and protected routes must keep redirecting.
  await page.goto('/invoices');
  await expect(page).toHaveURL(/\/login/);
  await page.reload();
  await expect(page).toHaveURL(/\/login/);
});

test('mobile validation points to the invalid field before any login request', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 650 });
  await page.goto('/login');
  const email = page.getByLabel('Email', { exact: true });
  const password = page.getByLabel('Password', { exact: true });
  const submit = page.getByRole('button', { name: 'Sign in', exact: true });
  await expect(email).toBeVisible();
  // Wait for hydration before sending keyboard input.
  await page.getByRole('button', { name: 'Show password' }).click();
  await expect(page.getByRole('button', { name: 'Hide password' })).toBeVisible();
  const attempts: string[] = [];
  page.on('request', request => {
    if (request.method() === 'POST' && request.url().endsWith('/auth/login')) {
      attempts.push(request.method());
    }
  });
  await email.fill('invalid');
  await submit.click();
  await expect(email).toBeFocused();
  await expect(email).toHaveAccessibleDescription('Enter a valid email address.');
  await email.fill('member@demo.test');
  await email.press('Enter');
  await expect(password).toBeFocused();
  await expect(password).toHaveAccessibleDescription('Enter your password.');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  expect(attempts).toHaveLength(0);
});
