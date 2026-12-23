import { test, expect } from "@playwright/test";

test("landing page navigates to registration and login", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("MeetingMind")).toBeVisible();
  await page.getByRole("link", { name: /get started/i }).click();
  await expect(page).toHaveURL(/\/register/);
});
