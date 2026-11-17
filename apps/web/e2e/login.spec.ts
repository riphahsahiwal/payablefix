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
});
