import { expect, test } from '@playwright/test';

test('logged-out visitors are sent to log in before seeing a schedule', async ({ page }) => {
	await page.goto('/schedule');
	await expect(page).toHaveURL(/\/login$/);
});
