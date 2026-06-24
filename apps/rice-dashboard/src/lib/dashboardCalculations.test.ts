import assert from "node:assert/strict";
import test from "node:test";
import {
  averageByYear,
  displayItemName,
  highestLowestRows,
  preferredInitialSelection,
  recentRowsThroughYear,
  tableRowsForPrefecture,
  yoyChange,
} from "./dashboardCalculations";
import type { PriceRecord } from "../types";

function price(overrides: Partial<PriceRecord>): PriceRecord {
  return {
    source_stats_data_id: "0003420453",
    source_table_name: "小売物価統計調査",
    item_code: "rice",
    item_name: "1001 うるち米(単一原料米,「コシヒカリ」)",
    area_code: "00000",
    area_name: "代表地点",
    prefecture_code: "13",
    prefecture_name: "東京都",
    year: 2024,
    period_type: "annual_average",
    price_yen: 3000,
    unit: "円",
    is_prefectural_capital: true,
    ...overrides,
  };
}

test("summary calculations rank selected prefecture and compute extremes", () => {
  const rows = [
    price({ prefecture_code: "01", prefecture_name: "北海道", price_yen: 3200 }),
    price({ prefecture_code: "13", prefecture_name: "東京都", price_yen: 2800 }),
    price({ prefecture_code: "40", prefecture_name: "福岡県", price_yen: 2600 }),
  ];

  assert.equal(highestLowestRows(rows).highest?.prefecture_name, "北海道");
  assert.equal(highestLowestRows(rows).lowest?.prefecture_name, "福岡県");
});

test("yoyChange returns null values when previous year data is missing", () => {
  const result = yoyChange(price({ price_yen: 3000 }), null);

  assert.equal(result.diff, null);
  assert.equal(result.percent, null);
  assert.equal(result.previous, null);
});

test("averageByYear uses only valid prefectural capital prices", () => {
  const rows = [
    price({ year: 2023, price_yen: 2000 }),
    price({ year: 2023, price_yen: 3000, prefecture_code: "14" }),
    price({ year: 2023, price_yen: 9000, is_prefectural_capital: false }),
    price({ year: 2024, price_yen: null }),
    price({ year: 2024, price_yen: 4000, prefecture_code: "14" }),
  ];

  assert.deepEqual(averageByYear(rows, "rice"), [
    { year: 2023, price_yen: 2500 },
    { year: 2024, price_yen: 4000 },
  ]);
});

test("preferredInitialSelection chooses latest year, item 01001, and Tokyo when available", () => {
  const result = preferredInitialSelection({
    items: [{ item_code: "01002" }, { item_code: "01001" }],
    years: [2023, 2025, 2024],
    prefectures: [{ prefecture_code: "40" }, { prefecture_code: "13" }],
    defaultPrefectureCode: "13",
  });

  assert.deepEqual(result, { itemCode: "01001", year: 2025, prefectureCode: "13" });
});

test("displayItemName removes item code and shortens rice item labels", () => {
  assert.equal(displayItemName("1001 うるち米(単一原料米,「コシヒカリ」)"), "うるち米（コシヒカリ）");
  assert.equal(displayItemName("1002 うるち米(単一原料米,「コシヒカリ」以外)"), "うるち米（コシヒカリ以外）");
});

test("recentRowsThroughYear limits trend rows to the latest five years through selected year", () => {
  const rows = [2019, 2020, 2021, 2022, 2023, 2024, 2025].map((year) => ({ year, price_yen: year }));

  assert.deepEqual(
    recentRowsThroughYear(rows, 2024).map((row) => row.year),
    [2020, 2021, 2022, 2023, 2024],
  );
});

test("tableRowsForPrefecture returns selected-prefecture rows newest first with yearly comparisons", () => {
  const rows = [
    price({ year: 2020, price_yen: 2100 }),
    price({ year: 2021, price_yen: 2205 }),
    price({ year: 2022, price_yen: 2000 }),
    price({ year: 2023, price_yen: 2300 }),
    price({ year: 2024, price_yen: 2500 }),
    price({ year: 2025, price_yen: 3000 }),
    price({ year: 2026, price_yen: 3300 }),
    price({ year: 2025, prefecture_code: "40", price_yen: 2800 }),
    price({ year: 2025, price_yen: 4000, is_prefectural_capital: false }),
    price({ item_code: "other", year: 2025, price_yen: 5000 }),
  ];

  const tableRows = tableRowsForPrefecture(rows, "rice", "13");

  assert.deepEqual(
    tableRows.map((row) => row.year),
    [2026, 2025, 2024, 2023, 2022, 2021, 2020],
  );
  assert.equal(tableRows[1].yoy_diff, 500);
  assert.equal(tableRows[1].yoy_percent, 20);
});
