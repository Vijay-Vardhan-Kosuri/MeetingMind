import { test, expect } from "@playwright/test";

test("tasks route requires authentication", async ({ page }) => {
  await page.goto("/tasks");
  await expect(page).toHaveURL(/\/login/);
});
