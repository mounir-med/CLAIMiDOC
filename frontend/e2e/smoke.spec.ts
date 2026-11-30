import { expect, test } from "@playwright/test";

test("le design system est accessible sans connexion", async ({ page }) => {
  await page.goto("/design-system");
  await expect(page.getByRole("heading", { name: "Design system" })).toBeVisible();
});

test("une page protégée redirige vers la connexion", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/login/);
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(page.getByText("Identifiant requis")).toBeVisible();
});
