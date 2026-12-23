import { expect, test } from '@playwright/test';
import { APPROVER, CLERK, VIEWER, login, logout } from './helpers';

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
