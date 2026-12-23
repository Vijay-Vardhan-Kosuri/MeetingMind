import { test, expect } from "@playwright/test";

test("forbidden page renders access denied message", async ({ page }) => {
  await page.goto("/403");
  await expect(page.getByText("Access Denied")).toBeVisible();
});
