import { test, expect } from "@playwright/test";
import { signIn } from "./helpers";
test("reload after AI Analysis stays signed in", async ({ page }) => {
  await signIn(page, "researcher");
  for (const path of ["/analysis", "/overview"]) {
    await page.goto(path); await page.waitForLoadState("networkidle");
    await page.reload(); await page.waitForLoadState("networkidle");
    await expect(page.getByRole("button", { name: /sign in/i })).toHaveCount(0);
    await expect(page).toHaveURL(new RegExp(path));
  }
  // Simulate a dropped /me request on reload: must retry, not sign out.
  let hits = 0;
  await page.route("**/api/auth/me", (route) => (++hits === 1 ? route.abort() : route.continue()));
  await page.reload(); await page.waitForLoadState("networkidle");
  await expect(page.getByRole("button", { name: /sign in/i })).toHaveCount(0);
  await expect.poll(() => hits, { timeout: 8000 }).toBeGreaterThan(1);
  await expect(page.getByRole('navigation').first()).toBeVisible();
  await expect(page.getByRole('button', { name: /sign in/i })).toHaveCount(0);
});
