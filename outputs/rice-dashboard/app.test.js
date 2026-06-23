const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

function loadCalculations() {
  const appPath = path.join(__dirname, "app.js");
  const code = fs.readFileSync(appPath, "utf8");
  const noopElement = {
    addEventListener() {},
    append() {},
    classList: {
      add() {},
      remove() {},
    },
    querySelector() {
      return noopElement;
    },
    replaceChildren() {},
    setAttribute() {},
    style: {},
  };
  const context = {
    console,
    document: {
      createElement() {
        return { ...noopElement };
      },
      createElementNS() {
        return { ...noopElement };
      },
      querySelector() {
        return { ...noopElement };
      },
    },
    fetch: async () => {
      throw new Error("fetch should not run during calculation tests");
    },
    window: { __dashboardTestMode: true },
  };
  context.globalThis = context;
  vm.runInNewContext(code, context, { filename: appPath });
  return context.window.dashboardCalculations;
}

test("summary calculations rank selected prefecture and compute deltas", () => {
  const calculations = loadCalculations();
  const rows = [
    { item_code: "rice", year: 2024, prefecture_code: "01", prefecture_name: "北海道", price_yen: 3200, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, prefecture_code: "13", prefecture_name: "東京都", price_yen: 2800, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, prefecture_code: "40", prefecture_name: "福岡県", price_yen: 2600, is_prefectural_capital: true },
  ];

  assert.equal(calculations.nationalAverage(rows), 2866.6666666666665);
  assert.equal(calculations.selectedRank(rows, "13").rank, 2);
  assert.equal(calculations.highestLowestRows(rows).highest.prefecture_name, "北海道");
  assert.equal(calculations.highestLowestRows(rows).lowest.prefecture_name, "福岡県");
});

test("yoyChange returns null values when previous year data is missing", () => {
  const calculations = loadCalculations();
  const result = calculations.yoyChange(
    { price_yen: 3000 },
    null
  );

  assert.equal(result.diff, null);
  assert.equal(result.percent, null);
  assert.equal(result.previous, null);
});

test("averageByYear uses only valid prefectural capital prices", () => {
  const calculations = loadCalculations();
  const rows = [
    { item_code: "rice", year: 2023, price_yen: 2000, is_prefectural_capital: true },
    { item_code: "rice", year: 2023, price_yen: 3000, is_prefectural_capital: true },
    { item_code: "rice", year: 2023, price_yen: 9000, is_prefectural_capital: false },
    { item_code: "rice", year: 2024, price_yen: null, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, price_yen: 4000, is_prefectural_capital: true },
  ];

  assert.deepEqual(JSON.parse(JSON.stringify(calculations.averageByYear(rows, "rice"))), [
    { year: 2023, price_yen: 2500 },
    { year: 2024, price_yen: 4000 },
  ]);
});

test("preferredInitialSelection chooses latest year, item 01001, and Tokyo when available", () => {
  const calculations = loadCalculations();
  const result = calculations.preferredInitialSelection({
    items: [{ item_code: "01002" }, { item_code: "01001" }],
    years: [2023, 2025, 2024],
    prefectures: [{ prefecture_code: "40" }, { prefecture_code: "13" }],
  });

  assert.deepEqual(JSON.parse(JSON.stringify(result)), { itemCode: "01001", year: 2025, prefectureCode: "13" });
});

test("displayItemName removes item code and shortens rice item labels", () => {
  const calculations = loadCalculations();

  assert.equal(calculations.displayItemName('1001 うるち米(単一原料米,「コシヒカリ」)'), "うるち米（コシヒカリ）");
  assert.equal(calculations.displayItemName('1002 うるち米(単一原料米,「コシヒカリ」以外)'), "うるち米（コシヒカリ以外）");
});

test("compactRankedRows keeps top rows, selected row, and bottom rows without duplicates", () => {
  const calculations = loadCalculations();
  const rows = Array.from({ length: 12 }, (_, index) => ({
    prefecture_code: String(index + 1).padStart(2, "0"),
    prefecture_name: `県${index + 1}`,
    price_yen: 1200 - index * 10,
    is_prefectural_capital: true,
  }));

  const compact = calculations.compactRankedRows(rows, "08");

  assert.deepEqual(JSON.parse(JSON.stringify(compact.map((entry) => entry.rank))), [1, 2, 3, 4, 5, 8, 10, 11, 12]);
  assert.equal(compact.find((entry) => entry.row.prefecture_code === "08").isSelected, true);
});

test("recentRowsThroughYear limits trend rows to the latest five years through selected year", () => {
  const calculations = loadCalculations();
  const rows = [2019, 2020, 2021, 2022, 2023, 2024, 2025].map((year) => ({ year, price_yen: year }));

  assert.deepEqual(calculations.recentRowsThroughYear(rows, 2024).map((row) => row.year), [2020, 2021, 2022, 2023, 2024]);
});

test("formatShortYear returns abbreviated year labels with apostrophe prefix", () => {
  const calculations = loadCalculations();

  assert.equal(calculations.formatShortYear(2021), "'21");
  assert.equal(calculations.formatShortYear(2002), "'02");
});

test("prefectureLegendLabel uses the selected prefecture name", () => {
  const calculations = loadCalculations();

  assert.equal(calculations.prefectureLegendLabel({ prefecture_name: "東京都" }), "東京都");
  assert.equal(calculations.prefectureLegendLabel(null), "選択都道府県");
});

test("chartTicks returns evenly spaced axis ticks", () => {
  const calculations = loadCalculations();

  assert.deepEqual(JSON.parse(JSON.stringify(calculations.chartTicks(1826, 5260, 5))), [1500, 2500, 3500, 4500, 5500]);
});

test("chartValueTicks contains every displayed line chart value with readable padding", () => {
  const calculations = loadCalculations();
  const values = [2344, 2288, 2323, 2951, 4928, 1850, 2120];

  const ticks = calculations.chartValueTicks(values, 5);

  assert.equal(ticks.length, 5);
  assert.equal(ticks[0] <= Math.min(...values), true);
  assert.equal(ticks[ticks.length - 1] >= Math.max(...values), true);
  assert.equal(ticks[0] < Math.min(...values), true);
  assert.equal(ticks[ticks.length - 1] > Math.max(...values), true);
  assert.deepEqual(JSON.parse(JSON.stringify(ticks)), [...ticks].sort((a, b) => a - b));
});

test("chartValueTicks handles widely separated and identical values", () => {
  const calculations = loadCalculations();

  const wideTicks = calculations.chartValueTicks([1200, 9800], 5);
  assert.equal(wideTicks[0] <= 1200, true);
  assert.equal(wideTicks[wideTicks.length - 1] >= 9800, true);

  const flatTicks = calculations.chartValueTicks([3000, 3000, 3000], 5);
  assert.equal(flatTicks.length, 5);
  assert.equal(flatTicks[0] < 3000, true);
  assert.equal(flatTicks[flatTicks.length - 1] > 3000, true);
  assert.equal(new Set(flatTicks).size, flatTicks.length);
});

test("trendRowsForPrefecture returns latest selected-prefecture rows with yoy values", () => {
  const calculations = loadCalculations();
  const rows = [
    { item_code: "rice", year: 2020, prefecture_code: "13", price_yen: 2100, is_prefectural_capital: true },
    { item_code: "rice", year: 2021, prefecture_code: "13", price_yen: 2205, is_prefectural_capital: true },
    { item_code: "rice", year: 2022, prefecture_code: "13", price_yen: 2000, is_prefectural_capital: true },
    { item_code: "rice", year: 2023, prefecture_code: "13", price_yen: null, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, prefecture_code: "13", price_yen: 2500, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "13", price_yen: 3000, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "40", price_yen: 2800, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "13", price_yen: 4000, is_prefectural_capital: false },
    { item_code: "other", year: 2025, prefecture_code: "13", price_yen: 5000, is_prefectural_capital: true },
  ];

  const trendRows = calculations.trendRowsForPrefecture(rows, "rice", "13", 2025, 4);

  assert.deepEqual(JSON.parse(JSON.stringify(trendRows)), [
    {
      item_code: "rice",
      year: 2025,
      prefecture_code: "13",
      price_yen: 3000,
      is_prefectural_capital: true,
      yoy_diff: 500,
      yoy_percent: 20,
      previous_price_yen: 2500,
    },
    {
      item_code: "rice",
      year: 2024,
      prefecture_code: "13",
      price_yen: 2500,
      is_prefectural_capital: true,
      yoy_diff: null,
      yoy_percent: null,
      previous_price_yen: null,
    },
    {
      item_code: "rice",
      year: 2022,
      prefecture_code: "13",
      price_yen: 2000,
      is_prefectural_capital: true,
      yoy_diff: -205,
      yoy_percent: -9.297052154195011,
      previous_price_yen: 2205,
    },
    {
      item_code: "rice",
      year: 2021,
      prefecture_code: "13",
      price_yen: 2205,
      is_prefectural_capital: true,
      yoy_diff: 105,
      yoy_percent: 5,
      previous_price_yen: 2100,
    },
  ]);
});

test("tableRowsForPrefecture returns all selected-prefecture rows newest first", () => {
  const calculations = loadCalculations();
  const rows = [
    { item_code: "rice", year: 2020, prefecture_code: "13", price_yen: 2100, is_prefectural_capital: true },
    { item_code: "rice", year: 2021, prefecture_code: "13", price_yen: 2205, is_prefectural_capital: true },
    { item_code: "rice", year: 2022, prefecture_code: "13", price_yen: 2000, is_prefectural_capital: true },
    { item_code: "rice", year: 2023, prefecture_code: "13", price_yen: 2300, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, prefecture_code: "13", price_yen: 2500, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "13", price_yen: 3000, is_prefectural_capital: true },
    { item_code: "rice", year: 2026, prefecture_code: "13", price_yen: 3300, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "40", price_yen: 2800, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "13", price_yen: 4000, is_prefectural_capital: false },
    { item_code: "other", year: 2025, prefecture_code: "13", price_yen: 5000, is_prefectural_capital: true },
  ];

  const tableRows = calculations.tableRowsForPrefecture(rows, "rice", "13", 2025);

  assert.deepEqual(tableRows.map((row) => row.year), [2026, 2025, 2024, 2023, 2022, 2021, 2020]);
  assert.equal(tableRows[1].yoy_diff, 500);
  assert.equal(tableRows[1].yoy_percent, 20);
});

test("tableInitialTopIndex places selected year at the bottom of the initial visible window", () => {
  const calculations = loadCalculations();
  const rows = [2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011, 2010, 2009, 2008, 2007, 2006, 2005, 2004, 2003, 2002].map((year) => ({ year }));

  assert.equal(calculations.tableInitialTopIndex(rows, 2025), 0);
  assert.equal(calculations.tableInitialTopIndex(rows, 2003), 17);
  assert.equal(calculations.tableInitialTopIndex(rows, 2002), 18);
  assert.equal(rows[calculations.tableInitialTopIndex(rows, 2002)].year, 2007);
});

test("tableBodyScrollTop offsets the target row within the table body", () => {
  const calculations = loadCalculations();

  assert.equal(calculations.tableBodyScrollTop(720, 120), 600);
  assert.equal(calculations.tableBodyScrollTop(120, 120), 0);
});

test("deltaClassNameForValue returns the shared delta class names", () => {
  const calculations = loadCalculations();

  assert.equal(calculations.deltaClassNameForValue(100), "deltaPlus");
  assert.equal(calculations.deltaClassNameForValue(-100), "deltaMinus");
  assert.equal(calculations.deltaClassNameForValue(0), "");
  assert.equal(calculations.deltaClassNameForValue(null), "");
});

test("tableRowsForPrefecture keeps yoy values based on the previous year", () => {
  const calculations = loadCalculations();
  const rows = [
    { item_code: "rice", year: 2023, prefecture_code: "13", price_yen: 2000, is_prefectural_capital: true },
    { item_code: "rice", year: 2024, prefecture_code: "13", price_yen: 2500, is_prefectural_capital: true },
    { item_code: "rice", year: 2025, prefecture_code: "13", price_yen: 3000, is_prefectural_capital: true },
  ];

  const tableRows = calculations.tableRowsForPrefecture(rows, "rice", "13", 2024);

  assert.deepEqual(tableRows.map((row) => row.year), [2025, 2024, 2023]);
  assert.equal(tableRows[0].yoy_diff, 500);
  assert.equal(tableRows[0].yoy_percent, 20);
});

test("loadDashboardData prefers embedded data before using fetch", async () => {
  const calculations = loadCalculations();
  const embedded = {
    manifest: { schema_version: "test" },
    items: [{ item_code: "01001" }],
    prefectures: [{ prefecture_code: "13" }],
    prices: [{ year: 2025 }],
  };
  let fetchCalled = false;

  const result = await calculations.loadDashboardData({
    embedded,
    fetchJson: async () => {
      fetchCalled = true;
      return {};
    },
  });

  assert.equal(fetchCalled, false);
  assert.deepEqual(JSON.parse(JSON.stringify(result)), embedded);
});
