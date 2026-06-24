import type { DashboardData, Item, Prefecture, PriceRecord } from "../types";

export type PrefecturalPriceRecord = PriceRecord & {
  prefecture_code: string;
  prefecture_name: string;
};

export interface RankedPriceRecord extends PrefecturalPriceRecord {
  price_yen: number;
  is_selected: boolean;
}

interface YearAverage {
  year: number;
  price_yen: number;
}

export interface YoyChange {
  diff: number | null;
  percent: number | null;
  previous: PriceRecord | null;
}

export interface TableRow extends PriceRecord {
  previous_price: number | null;
  yoy_diff: number | null;
  yoy_percent: number | null;
}

export interface ChartTrendPoint {
  year: number;
  prefPrice: number | null;
  avgPrice: number | null;
}

export interface InitialSelection {
  itemCode: string | null;
  year: number | null;
  prefectureCode: string | null;
}

export interface DashboardViewModel {
  currentPrice: number | null;
  nationalAvg: number | null;
  nationalAvgYoyDiff: number | null;
  nationalAvgYoyRatio: number | null;
  diffFromAvg: number | null;
  ratioFromAvg: number | null;
  yoyDiff: number | null;
  yoyRatio: number | null;
  ranking: RankedPriceRecord[];
  selectedRank: number;
  highestPref: RankedPriceRecord | null;
  lowestPref: RankedPriceRecord | null;
  trendData: ChartTrendPoint[];
  tableData: TableRow[];
  prefName: string;
}

export function isValidPrice(value: number | null | undefined): value is number {
  return value !== null && value !== undefined && !Number.isNaN(Number(value));
}

export function priceValue(row: Pick<PriceRecord, "price_yen">): number {
  return Number(row.price_yen);
}

export function hasPrefecture(row: PriceRecord): row is PrefecturalPriceRecord {
  return row.prefecture_code !== null && row.prefecture_name !== null;
}

export function dashboardItems(items: Item[]): Item[] {
  const included = items.filter((item) => item.include_in_dashboard);
  return included.length > 0 ? included : items;
}

export function displayItemName(itemNameOrCode: string | null | undefined): string {
  if (!itemNameOrCode) return "未検出";
  if (itemNameOrCode === "01001") return "うるち米（コシヒカリ）";
  if (itemNameOrCode === "01002") return "うるち米（コシヒカリ以外）";
  if (itemNameOrCode.includes("コシヒカリ」以外")) return "うるち米（コシヒカリ以外）";
  if (itemNameOrCode.includes("コシヒカリ」")) return "うるち米（コシヒカリ）";
  return itemNameOrCode.replace(/^\d+\s*/, "");
}

export function displayPrefectureName(prefecture: Pick<Prefecture, "prefecture_name" | "prefecture_code">): string {
  return prefecture.prefecture_name || prefecture.prefecture_code;
}

export function nationalAverage(rows: PriceRecord[]): number | null {
  const validRows = rows.filter((row) => isValidPrice(row.price_yen));
  if (validRows.length === 0) return null;
  const total = validRows.reduce((sum, row) => sum + priceValue(row), 0);
  return total / validRows.length;
}

export function rankedRows(rows: PriceRecord[]): PrefecturalPriceRecord[] {
  return rows
    .filter((row) => isValidPrice(row.price_yen))
    .filter(hasPrefecture)
    .sort((a, b) => {
      const priceDiff = priceValue(b) - priceValue(a);
      if (priceDiff !== 0) return priceDiff;
      return String(a.prefecture_code || "").localeCompare(String(b.prefecture_code || ""));
    });
}

export function yoyChange(currentRow: PriceRecord | null | undefined, previousRow: PriceRecord | null | undefined): YoyChange {
  if (!currentRow || !previousRow || !isValidPrice(currentRow.price_yen) || !isValidPrice(previousRow.price_yen)) {
    return { diff: null, percent: null, previous: previousRow ?? null };
  }
  const diff = priceValue(currentRow) - priceValue(previousRow);
  return {
    diff,
    percent: priceValue(previousRow) === 0 ? null : (diff / priceValue(previousRow)) * 100,
    previous: previousRow,
  };
}

export function highestLowestRows(rows: PriceRecord[]): { highest: PrefecturalPriceRecord | null; lowest: PrefecturalPriceRecord | null } {
  const ranked = rankedRows(rows);
  if (ranked.length === 0) return { highest: null, lowest: null };
  return { highest: ranked[0], lowest: ranked[ranked.length - 1] };
}

export function averageByYear(rows: PriceRecord[], itemCode: string): YearAverage[] {
  const groups = new Map<number, PriceRecord[]>();
  rows.forEach((row) => {
    if (row.item_code !== itemCode || row.is_prefectural_capital !== true || !isValidPrice(row.price_yen)) return;
    const year = Number(row.year);
    groups.set(year, [...(groups.get(year) ?? []), row]);
  });

  return [...groups.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([year, yearRows]) => ({ year, price_yen: nationalAverage(yearRows) ?? 0 }));
}

export function recentRowsThroughYear<T extends { year: number }>(rows: T[], selectedYear: number, count = 5): T[] {
  return rows
    .filter((row) => Number(row.year) <= Number(selectedYear))
    .sort((a, b) => Number(a.year) - Number(b.year))
    .slice(-count);
}

export function tableRowsForPrefecture(rows: PriceRecord[], itemCode: string, prefectureCode: string): TableRow[] {
  const selectedRows = rows
    .filter((row) => row.item_code === itemCode && row.prefecture_code === prefectureCode && row.is_prefectural_capital === true)
    .sort((a, b) => Number(b.year) - Number(a.year));
  const rowsByYear = new Map(selectedRows.map((row) => [Number(row.year), row]));

  return selectedRows.map((row) => {
    const previous = rowsByYear.get(Number(row.year) - 1) ?? null;
    const change = yoyChange(row, previous);
    return {
      ...row,
      previous_price: previous?.price_yen ?? null,
      yoy_diff: change.diff,
      yoy_percent: change.percent,
    };
  });
}

export function preferredInitialSelection({
  items,
  years,
  prefectures,
  defaultPrefectureCode = "13",
}: {
  items: Pick<Item, "item_code">[];
  years: number[];
  prefectures: Pick<Prefecture, "prefecture_code">[];
  defaultPrefectureCode?: string | null;
}): InitialSelection {
  const itemCode = items.find((item) => item.item_code === "01001")?.item_code ?? items[0]?.item_code ?? null;
  const year = years.length > 0 ? Math.max(...years) : null;
  const preferredPrefectureCode = defaultPrefectureCode ?? "13";
  const prefectureCode =
    prefectures.find((prefecture) => prefecture.prefecture_code === preferredPrefectureCode)?.prefecture_code ??
    prefectures.find((prefecture) => prefecture.prefecture_code === "13")?.prefecture_code ??
    prefectures[0]?.prefecture_code ??
    null;

  return { itemCode, year, prefectureCode };
}

export function availableYears(data: DashboardData): number[] {
  const yearRange = data.manifest.year_range;
  if (yearRange) {
    return Array.from(
      { length: yearRange.end - yearRange.start + 1 },
      (_, index) => yearRange.end - index,
    );
  }
  return [...new Set(data.prices.map((row) => Number(row.year)))].sort((a, b) => b - a);
}

export function buildDashboardViewModel(data: DashboardData, selectedItem: string, selectedYear: number, selectedPrefecture: string): DashboardViewModel {
  const itemPrices = data.prices.filter((price) => price.item_code === selectedItem && price.is_prefectural_capital);
  const currentYearPrices = itemPrices.filter((price) => Number(price.year) === Number(selectedYear));
  const previousYearPrices = itemPrices.filter((price) => Number(price.year) === Number(selectedYear) - 1);
  const selectedCurrent = currentYearPrices.find((price) => price.prefecture_code === selectedPrefecture) ?? null;
  const selectedPrevious = previousYearPrices.find((price) => price.prefecture_code === selectedPrefecture) ?? null;
  const currentPrice = selectedCurrent?.price_yen ?? null;
  const selectedYoy = yoyChange(selectedCurrent, selectedPrevious);

  const nationalAvg = nationalAverage(currentYearPrices);
  const previousNationalAvg = nationalAverage(previousYearPrices);
  const nationalAvgYoyDiff = isValidPrice(nationalAvg) && isValidPrice(previousNationalAvg) ? nationalAvg - previousNationalAvg : null;
  const nationalAvgYoyRatio =
    isValidPrice(nationalAvgYoyDiff) && isValidPrice(previousNationalAvg) && previousNationalAvg !== 0
      ? (nationalAvgYoyDiff / previousNationalAvg) * 100
      : null;
  const diffFromAvg = isValidPrice(currentPrice) && isValidPrice(nationalAvg) ? currentPrice - nationalAvg : null;
  const ratioFromAvg = isValidPrice(diffFromAvg) && isValidPrice(nationalAvg) && nationalAvg !== 0 ? (diffFromAvg / nationalAvg) * 100 : null;

  const ranking = rankedRows(currentYearPrices).map((price) => ({
    ...price,
    price_yen: priceValue(price),
    is_selected: price.prefecture_code === selectedPrefecture,
  }));
  const selectedRankValue = ranking.findIndex((row) => row.prefecture_code === selectedPrefecture) + 1;
  const highestLowest = highestLowestRows(currentYearPrices);

  const trendAverages = new Map(averageByYear(data.prices, selectedItem).map((row) => [row.year, row.price_yen]));
  const selectedRowsByYear = new Map(
    itemPrices.filter((price) => price.prefecture_code === selectedPrefecture).map((price) => [Number(price.year), price]),
  );
  const trendData = recentRowsThroughYear(
    availableYears(data)
      .map((year) => ({
        year,
        prefPrice: selectedRowsByYear.get(year)?.price_yen ?? null,
        avgPrice: trendAverages.get(year) ?? null,
      }))
      .filter((row) => row.year <= selectedYear)
      .sort((a, b) => a.year - b.year),
    selectedYear,
    6,
  );

  const prefName = data.prefectures.find((prefecture) => prefecture.prefecture_code === selectedPrefecture)?.prefecture_name ?? "";

  return {
    currentPrice,
    nationalAvg,
    nationalAvgYoyDiff,
    nationalAvgYoyRatio,
    diffFromAvg,
    ratioFromAvg,
    yoyDiff: selectedYoy.diff,
    yoyRatio: selectedYoy.percent,
    ranking,
    selectedRank: selectedRankValue,
    highestPref: highestLowest.highest ? { ...highestLowest.highest, price_yen: priceValue(highestLowest.highest), is_selected: false } : null,
    lowestPref: highestLowest.lowest ? { ...highestLowest.lowest, price_yen: priceValue(highestLowest.lowest), is_selected: false } : null,
    trendData,
    tableData: tableRowsForPrefecture(data.prices, selectedItem, selectedPrefecture),
    prefName,
  };
}
