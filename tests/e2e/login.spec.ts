import { test, expect } from '../fixtures';
import { USERS } from '../data/users';

test.describe('Login', () => {
  test.beforeEach(async ({ loginPage }) => {
    await loginPage.goto();
  });

  test('standard user can log in', async ({ loginPage, inventoryPage }) => {
    await loginPage.login(USERS.standard);
    await inventoryPage.expectLoaded();
  });

  // TC-2. Slow login is known issue KI-LOGIN-1, so allow up to 10s instead of the default 5s.
  test('performance glitch user can log in', async ({ loginPage, inventoryPage }) => {
    await loginPage.login(USERS.performanceGlitch);
    await inventoryPage.expectLoaded({ timeout: 10_000 });
  });

  test('locked out user sees error', async ({ loginPage }) => {
    await loginPage.login(USERS.lockedOut);
    await expect(loginPage.error).toContainText('locked out');
  });

  test('wrong password is rejected', async ({ loginPage }) => {
    await loginPage.login(USERS.standard, 'wrong');
    await expect(loginPage.error).toBeVisible();
  });
});
