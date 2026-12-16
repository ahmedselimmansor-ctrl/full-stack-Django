import { expect, test } from "@playwright/test";

test("home page lists seeded products", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByTestId("product-card").first()).toBeVisible({ timeout: 15_000 });
});

test("full purchase flow: register, add to cart, checkout, pay", async ({ page }) => {
  const email = `e2e-${Date.now()}@example.com`;

  await page.goto("/register");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("e2e-Secret!42");
  await page.getByRole("button", { name: "Register" }).click();
  await expect(page.getByTestId("navbar")).toContainText("Orders");

  await page.goto("/");
  await page.getByTestId("product-card").first().click();
  await page.getByTestId("add-to-cart").click();
  await expect(page.getByRole("status")).toContainText("Added to cart");

  await page.goto("/cart");
  await expect(page.getByTestId("cart")).toBeVisible();
  await page.getByTestId("checkout-btn").click();
  await page.getByTestId("shipping-address").fill("1 Test Lane, E2E City, 12345");
  await page.getByTestId("place-order").click();

  await page.getByTestId("pay-now").click();
  await expect(page.getByTestId("order-status")).toHaveText("paid", { timeout: 15_000 });
});
