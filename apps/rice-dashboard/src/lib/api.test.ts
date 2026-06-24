import assert from "node:assert/strict";
import test from "node:test";
import { fetchDashboardData } from "./api";

function jsonResponse(payload: unknown): Response {
  return new Response(JSON.stringify(payload), {
    status: 200,
    headers: { "content-type": "application/json" },
  });
}

function installFetchResponses(payloads: unknown[]): void {
  const responses = payloads.map(jsonResponse);
  globalThis.fetch = async () => {
    const response = responses.shift();
    if (!response) throw new Error("unexpected fetch");
    return response;
  };
}

const validManifest = {
  schema_version: "1.0.0",
  retrieved_at: "2026-06-22T12:00:00Z",
  generated_at: "2026-06-22T12:01:00Z",
  stats_data_id: "0003420453",
  source_table_name: "小売物価統計調査",
  source_url: "https://www.e-stat.go.jp/dbview?sid=0003420453",
  default_prefecture_code: null,
  target_items: ["01001"],
  year_range: null,
  record_count: 0,
  files: {
    manifest: "/data/manifest.json",
    items: "/data/items.json",
    prefectures: "/data/prefectures.json",
    prices_annual: "/data/prices.annual.json",
    representative_areas: "/data/representative_areas.json",
  },
  notes: ["テスト"],
};

const validItems = [
  {
    item_code: "01001",
    item_name: null,
    validation_status: "missing",
    is_primary_target: true,
    include_in_dashboard: false,
    note: "対象表のメタ情報に品目コードが見つかりません。",
  },
];

const validPrefectures = [
  {
    prefecture_code: "13",
    prefecture_name: "東京都",
    capital_city: "東京",
    current_representative_area_code: "13100",
  },
];

const validRepresentativeAreas = [
  {
    prefecture_code: "13",
    prefecture_name: "東京都",
    area_code: "13100",
    valid_from_year: 2000,
    valid_to_year: null,
    note: "東京",
  },
];

test("fetchDashboardData validates public JSON and maps prices_annual to DashboardData prices", async () => {
  installFetchResponses([validManifest, validItems, validPrefectures, validRepresentativeAreas, []]);

  const data = await fetchDashboardData();

  assert.equal(data.manifest.default_prefecture_code, null);
  assert.equal(data.manifest.year_range, null);
  assert.equal(data.representativeAreas[0].valid_to_year, null);
  assert.deepEqual(data.prices, []);
});

test("fetchDashboardData rejects malformed public JSON before rendering", async () => {
  installFetchResponses([
    { ...validManifest, year_range: { start: "2024", end: 2025 } },
    validItems,
    validPrefectures,
    validRepresentativeAreas,
    [],
  ]);

  await assert.rejects(fetchDashboardData, /manifest\.year_range\.start/);
});

test("fetchDashboardData rejects non-e-Stat source URLs", async () => {
  installFetchResponses([
    { ...validManifest, source_url: "https://example.com/dbview?sid=0003420453" },
    validItems,
    validPrefectures,
    validRepresentativeAreas,
    [],
  ]);

  await assert.rejects(fetchDashboardData, /manifest\.source_url/);
});
