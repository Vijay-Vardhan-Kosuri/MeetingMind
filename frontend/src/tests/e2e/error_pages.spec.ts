import { test, expect } from "@playwright/test";

test("unknown route renders 404 page", async ({ page }) => {
  await page.goto("/non-existent-route-xyz");
  await expect(page).toHaveURL(/\/404/);
  await expect(page.getByText("Page not found")).toBeVisible();
});
