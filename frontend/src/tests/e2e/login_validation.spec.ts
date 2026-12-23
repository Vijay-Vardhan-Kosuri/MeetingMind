import { test, expect } from "@playwright/test";

test("login page displays validation errors on empty submit", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByText(/enter a valid email address/i)).toBeVisible();
});
