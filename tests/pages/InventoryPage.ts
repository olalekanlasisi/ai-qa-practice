import { expect, type Locator, type Page } from '@playwright/test';

export class InventoryPage {
  static readonly url = /inventory\.html/;

  readonly list: Locator;

  constructor(readonly page: Page) {
    this.list = page.getByTestId('inventory-list');
  }

  async goto() {
    await this.page.goto('/inventory.html');
  }

  /** Asserts the Products page is shown. Pass a longer timeout for slow users. */
  async expectLoaded(options: { timeout?: number } = {}) {
    await expect(this.page).toHaveURL(InventoryPage.url, options);
    await expect(this.list).toBeVisible(options);
  }
}
