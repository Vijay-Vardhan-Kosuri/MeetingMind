import { test, expect } from "@playwright/test";

test("meetings route requires authentication", async ({ page }) => {
  await page.goto("/meetings");
  await expect(page).toHaveURL(/\/login/);
});
