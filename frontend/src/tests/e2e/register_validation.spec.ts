import { test, expect } from "@playwright/test";

test("register page displays validation errors on empty submit", async ({ page }) => {
  await page.goto("/register");
  await page.getByRole("button", { name: /create account/i }).click();
  await expect(page.getByText(/first name is required/i)).toBeVisible();
});
