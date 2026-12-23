import { test, expect } from "@playwright/test";

test("forgot password page renders reset request form", async ({ page }) => {
  await page.goto("/forgot-password");
  await expect(page.getByText("Reset your password")).toBeVisible();
  await expect(page.getByRole("button", { name: /send reset instructions/i })).toBeVisible();
});
