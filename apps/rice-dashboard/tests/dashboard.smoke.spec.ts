import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  const consoleErrors: string[] = [];
  page.on("console", (message) => {
    if (message.type() === "error") {
      consoleErrors.push(message.text());
    }
  });
  page.on("pageerror", (error) => {
    consoleErrors.push(error.message);
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { name: "米価格ダッシュボード" })).toBeVisible();
  await expect(page.getByLabel("品目")).toBeVisible();
  await expect(page.getByLabel("年")).toBeVisible();
  await expect(page.getByLabel("都道府県")).toBeVisible();

  expect(consoleErrors).toEqual([]);
});

test("dashboard loads public JSON and allows filter changes", async ({ page }) => {
  const dataResponses = Promise.all([
    page.waitForResponse((response) => response.url().endsWith("/data/manifest.json") && response.ok()),
    page.waitForResponse((response) => response.url().endsWith("/data/items.json") && response.ok()),
    page.waitForResponse((response) => response.url().endsWith("/data/prefectures.json") && response.ok()),
    page.waitForResponse((response) => response.url().endsWith("/data/prices.annual.json") && response.ok()),
  ]);

  await page.reload();
  await dataResponses;

  await page.getByLabel("品目").selectOption({ index: 0 });
  await page.getByLabel("年").selectOption({ index: 0 });
  await page.getByLabel("都道府県").selectOption("13");

  await expect(page.getByText("東京都の小売価格")).toBeVisible();
  await expect(page.getByText("全国の平均価格")).toBeVisible();
  await expect(page.getByText("都道府県別の小売価格")).toBeVisible();
  await expect(page.getByText("全期間の価格推移")).toBeVisible();
});
