const state = {
  manifest: null,
  items: [],
  prefectures: [],
  prices: [],
  itemCode: null,
  year: null,
  prefectureCode: null,
};

const els = {
  itemSelect: document.querySelector("#itemSelect"),
  yearSelect: document.querySelector("#yearSelect"),
  prefectureSelect: document.querySelector("#prefectureSelect"),
  updatedAt: document.querySelector("#updatedAt"),
  sourceLink: document.querySelector("#sourceLink"),
  summaryTitle: document.querySelector("#summaryTitle"),
  summaryDescription: document.querySelector("#summaryDescription"),
  summaryScope: document.querySelector("#summaryScope"),
  selectedPrice: document.querySelector("#selectedPrice"),
  selectedPriceSub: document.querySelector("#selectedPriceSub"),
  nationalRank: document.querySelector("#nationalRank"),
  nationalRankSub: document.querySelector("#nationalRankSub"),
  nationalDelta: document.querySelector("#nationalDelta"),
  nationalDeltaSub: document.querySelector("#nationalDeltaSub"),
  yoyDelta: document.querySelector("#yoyDelta"),
  yoyDeltaSub: document.querySelector("#yoyDeltaSub"),
  highestPrice: document.querySelector("#highestPrice"),
  highestPriceSub: document.querySelector("#highestPriceSub"),
  lowestPrice: document.querySelector("#lowestPrice"),
  lowestPriceSub: document.querySelector("#lowestPriceSub"),
  barChart: document.querySelector("#barChart"),
  lineChart: document.querySelector("#lineChart"),
  priceTable: document.querySelector("#priceTable"),
  dataStatus: document.querySelector("#dataStatus"),
};

async function loadJson(path) {
  const response = await fetch(path, { cache: "no-cache" });
  if (!response.ok) {
    throw new Error(`${path} returned ${response.status}`);
  }
  return response.json();
}

async function loadDashboardData({ embedded = window.__RICE_DASHBOARD_DATA__, fetchJson = loadJson } = {}) {
  if (embedded) {
    return {
      manifest: embedded.manifest,
      items: embedded.items,
      prefectures: embedded.prefectures,
      prices: embedded.prices,
    };
  }
  const [manifest, items, prefectures, prices] = await Promise.all([
    fetchJson("./data/manifest.json"),
    fetchJson("./data/items.json"),
    fetchJson("./data/prefectures.json"),
    fetchJson("./data/prices.annual.json"),
  ]);
  return { manifest, items, prefectures, prices };
}

function isValidPrice(value) {
  return value !== null && value !== undefined && !Number.isNaN(Number(value));
}

function priceValue(row) {
  return Number(row.price_yen);
}

function activeItems() {
  const included = state.items.filter((item) => item.include_in_dashboard);
  return included.length ? included : state.items;
}

function displayItemName(itemName) {
  if (!itemName) return "未検出";
  if (itemName.includes("コシヒカリ」以外")) return "うるち米（コシヒカリ以外）";
  if (itemName.includes("コシヒカリ」")) return "うるち米（コシヒカリ）";
  return itemName.replace(/^\d+\s*/, "");
}

function selectedItem() {
  return state.items.find((item) => item.item_code === state.itemCode);
}

function selectedPrefecture() {
  return state.prefectures.find((prefecture) => prefecture.prefecture_code === state.prefectureCode);
}

function currentCapitalRows() {
  return state.prices.filter(
    (row) =>
      row.item_code === state.itemCode &&
      Number(row.year) === Number(state.year) &&
      row.is_prefectural_capital === true &&
      isValidPrice(row.price_yen)
  );
}

function selectedCapitalRow(rows = currentCapitalRows()) {
  return rows.find((row) => row.prefecture_code === state.prefectureCode) || null;
}

function nationalAverage(rows) {
  if (!rows.length) return null;
  const total = rows.reduce((sum, row) => sum + priceValue(row), 0);
  return total / rows.length;
}

function rankedRows(rows) {
  return [...rows].sort((a, b) => {
    const priceDiff = priceValue(b) - priceValue(a);
    if (priceDiff !== 0) return priceDiff;
    return String(a.prefecture_code || "").localeCompare(String(b.prefecture_code || ""));
  });
}

function compactRankedRows(rows, selectedPrefectureCode, { topCount = 5, bottomCount = 3 } = {}) {
  const ranked = rankedRows(rows);
  const selectedIndex = ranked.findIndex((row) => row.prefecture_code === selectedPrefectureCode);
  const selectedWindow = selectedIndex >= 0 ? [selectedIndex] : [];
  const indexes = new Set([
    ...Array.from({ length: Math.min(topCount, ranked.length) }, (_, index) => index),
    ...selectedWindow,
    ...Array.from({ length: Math.min(bottomCount, ranked.length) }, (_, index) => ranked.length - bottomCount + index).filter((index) => index >= 0),
  ]);
  return [...indexes]
    .sort((a, b) => a - b)
    .map((index) => ({
      rank: index + 1,
      row: ranked[index],
      isSelected: ranked[index]?.prefecture_code === selectedPrefectureCode,
    }))
    .filter((entry) => entry.row);
}

function selectedRank(rows, prefectureCode = state.prefectureCode) {
  const ranked = rankedRows(rows);
  const index = ranked.findIndex((row) => row.prefecture_code === prefectureCode);
  if (index < 0) return null;
  return { rank: index + 1, total: ranked.length, row: ranked[index] };
}

function previousYearRow() {
  return (
    state.prices.find(
      (row) =>
        row.item_code === state.itemCode &&
        Number(row.year) === Number(state.year) - 1 &&
        row.prefecture_code === state.prefectureCode &&
        row.is_prefectural_capital === true &&
        isValidPrice(row.price_yen)
    ) || null
  );
}

function yoyChange(currentRow = selectedCapitalRow(), previousRow = previousYearRow()) {
  if (!currentRow || !previousRow || !isValidPrice(currentRow.price_yen) || !isValidPrice(previousRow.price_yen)) {
    return { diff: null, percent: null, previous: previousRow };
  }
  const diff = priceValue(currentRow) - priceValue(previousRow);
  return {
    diff,
    percent: priceValue(previousRow) === 0 ? null : (diff / priceValue(previousRow)) * 100,
    previous: previousRow,
  };
}

function highestLowestRows(rows) {
  if (!rows.length) return { highest: null, lowest: null };
  const ranked = rankedRows(rows);
  return { highest: ranked[0], lowest: ranked[ranked.length - 1] };
}

function averageByYear(pricesOrItemCode, maybeItemCode) {
  const rows = Array.isArray(pricesOrItemCode) ? pricesOrItemCode : state.prices;
  const itemCode = Array.isArray(pricesOrItemCode) ? maybeItemCode : pricesOrItemCode;
  const groups = new Map();
  rows.forEach((row) => {
    if (row.item_code !== itemCode || row.is_prefectural_capital !== true || !isValidPrice(row.price_yen)) return;
    const year = Number(row.year);
    if (!groups.has(year)) groups.set(year, []);
    groups.get(year).push(row);
  });
  return [...groups.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([year, yearRows]) => ({ year, price_yen: nationalAverage(yearRows) }));
}

function recentRowsThroughYear(rows, selectedYear, count = 5) {
  const year = Number(selectedYear);
  return rows
    .filter((row) => Number(row.year) <= year)
    .sort((a, b) => Number(a.year) - Number(b.year))
    .slice(-count);
}

function preferredInitialSelection({ items, years, prefectures }) {
  const sortedYears = [...years].sort((a, b) => Number(b) - Number(a));
  return {
    itemCode: items.find((item) => item.item_code === "01001")?.item_code || items[0]?.item_code || null,
    year: sortedYears[0] || null,
    prefectureCode:
      prefectures.find((prefecture) => prefecture.prefecture_code === "13")?.prefecture_code ||
      prefectures[0]?.prefecture_code ||
      null,
  };
}

function formatYen(value) {
  if (!isValidPrice(value)) return "-";
  return `${Math.round(Number(value)).toLocaleString("ja-JP")}円`;
}

function formatSignedYen(value) {
  if (!isValidPrice(value)) return "-";
  const rounded = Math.round(Number(value));
  if (rounded > 0) return `+${rounded.toLocaleString("ja-JP")}円`;
  if (rounded < 0) return `${rounded.toLocaleString("ja-JP")}円`;
  return "±0円";
}

function formatPercent(value) {
  if (!isValidPrice(value)) return "-";
  return `${Number(value).toFixed(1)}%`;
}

function formatSignedPercent(value) {
  if (!isValidPrice(value)) return "-";
  const number = Number(value);
  if (number > 0) return `+${number.toFixed(1)}%`;
  if (number < 0) return `${number.toFixed(1)}%`;
  return "0.0%";
}

function setText(element, value) {
  element.textContent = value;
}

function setDeltaClass(element, value) {
  element.classList.remove("deltaPlus", "deltaMinus");
  if (!isValidPrice(value) || Number(value) === 0) return;
  element.classList.add(Number(value) > 0 ? "deltaPlus" : "deltaMinus");
}

function setOptions(select, values, labelFn, valueFn) {
  select.replaceChildren();
  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = valueFn(value);
    option.textContent = labelFn(value);
    select.append(option);
  });
}

function showEmpty(element, message) {
  const empty = document.createElement("div");
  empty.className = "empty";
  empty.textContent = message;
  element.replaceChildren(empty);
}

function escapeSvgText(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderSummary() {
  const rows = currentCapitalRows();
  const current = selectedCapitalRow(rows);
  const average = nationalAverage(rows);
  const rank = selectedRank(rows);
  const yoy = yoyChange(current);
  const { highest, lowest } = highestLowestRows(rows);
  const itemName = displayItemName(selectedItem()?.item_name) || "選択品目";
  const prefectureName = selectedPrefecture()?.prefecture_name || "選択都道府県";
  const selectedPrice = current ? priceValue(current) : null;
  const averageDelta = current && isValidPrice(average) ? selectedPrice - average : null;
  const averageDeltaPercent = isValidPrice(averageDelta) && average ? (averageDelta / average) * 100 : null;

  setText(els.summaryTitle, `${prefectureName}の${state.year || "-"}年の状況`);
  setText(els.summaryDescription, `${itemName}の県庁所在地価格を全国比較します。`);
  setText(els.summaryScope, `${rows.length.toLocaleString("ja-JP")}都道府県`);
  setText(els.selectedPrice, formatYen(selectedPrice));
  setText(els.selectedPriceSub, current ? `${current.area_name || prefectureName}の年平均価格` : "選択条件のデータなし");

  setText(els.nationalRank, rank ? `${rank.rank}位 / ${rank.total}都道府県` : "-");
  setText(els.nationalRankSub, "価格が高い順");

  setText(
    els.nationalDelta,
    isValidPrice(averageDelta) ? `${formatSignedYen(averageDelta)}（${formatSignedPercent(averageDeltaPercent)}）` : "-"
  );
  setText(els.nationalDeltaSub, isValidPrice(average) ? `全国平均 ${formatYen(average)}` : "全国平均データなし");
  setDeltaClass(els.nationalDelta, averageDelta);

  setText(els.yoyDelta, isValidPrice(yoy.diff) ? `${formatSignedYen(yoy.diff)}（${formatSignedPercent(yoy.percent)}）` : "-");
  setText(els.yoyDeltaSub, yoy.previous ? `${Number(state.year) - 1}年: ${formatYen(yoy.previous.price_yen)}` : "前年データなし");
  setDeltaClass(els.yoyDelta, yoy.diff);

  setText(els.highestPrice, highest ? `${highest.prefecture_name} ${formatYen(highest.price_yen)}` : "-");
  setText(els.highestPriceSub, highest?.area_name || "データなし");
  setText(els.lowestPrice, lowest ? `${lowest.prefecture_name} ${formatYen(lowest.price_yen)}` : "-");
  setText(els.lowestPriceSub, lowest?.area_name || "データなし");
  setText(
    els.updatedAt,
    state.manifest?.retrieved_at ? `データ取得日: ${state.manifest.retrieved_at.slice(0, 10)}` : "データ未取得"
  );
  if (state.manifest?.source_url) els.sourceLink.href = state.manifest.source_url;
}

function renderBarChart() {
  const rows = currentCapitalRows();
  if (!rows.length) {
    showEmpty(els.barChart, "表示できる年平均価格データがありません。");
    return;
  }

  const average = nationalAverage(rows);
  const entries = compactRankedRows(rows, state.prefectureCode);
  const width = 760;
  const rowHeight = 24;
  const top = 24;
  const bottom = 42;
  const height = entries.length * rowHeight + top + bottom;
  const left = 132;
  const right = 92;
  const plotWidth = width - left - right;
  const maxValue = Math.max(...rows.map(priceValue), average || 0);
  const minAxis = Math.max(0, Math.min(...rows.map(priceValue)) - 250);
  const range = Math.max(1, maxValue - minAxis);
  const xFor = (price) => left + ((price - minAxis) / range) * plotWidth;
  const avgX = average ? xFor(average) : null;

  const bars = entries
    .map((entry, index) => {
      const { row, rank, isSelected } = entry;
      const y = top + index * rowHeight;
      const label = `${rank}位 ${row.prefecture_name}${isSelected ? "（選択中）" : ""}`;
      const barWidth = Math.max(2, xFor(priceValue(row)) - left);
      const labelClass = isSelected ? "label--selected" : "barLabel";
      const valueClass = isSelected ? "value--selected" : "barLabel";
      const barClass = isSelected ? "bar--selected" : "bar";
      return `
        <text class="${labelClass}" x="0" y="${y + 15}">${escapeSvgText(label)}</text>
        <rect class="${barClass}" x="${left}" y="${y + 3}" width="${barWidth}" height="15" rx="4"></rect>
        <text class="${valueClass}" x="${left + barWidth + 8}" y="${y + 15}">${escapeSvgText(formatYen(row.price_yen))}</text>
      `;
    })
    .join("");

  const averageLine = avgX
    ? `
      <line class="averageLine" x1="${avgX}" y1="20" x2="${avgX}" y2="${height - 34}"></line>
      <text class="axisLabel" x="${avgX + 6}" y="${height - 14}">全国平均 ${escapeSvgText(formatYen(average))}</text>
    `
    : "";

  els.barChart.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      <line class="axis" x1="${left}" y1="${height - 34}" x2="${width - right + 20}" y2="${height - 34}"></line>
      ${averageLine}
      ${bars}
      <text class="axisLabel" x="${left}" y="${height - 12}">${escapeSvgText(formatYen(minAxis))}</text>
      <text class="axisLabel" x="${width - right - 26}" y="${height - 12}">${escapeSvgText(formatYen(maxValue))}</text>
    </svg>
  `;
}

function linePoints(rows, xFor, yFor) {
  return rows.map((row) => `${xFor(row.year)},${yFor(row.price_yen)}`).join(" ");
}

function renderLineChart() {
  const selectedRows = state.prices
    .filter(
      (row) =>
        row.item_code === state.itemCode &&
        row.prefecture_code === state.prefectureCode &&
        row.is_prefectural_capital === true &&
        isValidPrice(row.price_yen)
    )
    .map((row) => ({ ...row, price_yen: priceValue(row), year: Number(row.year) }))
    .sort((a, b) => a.year - b.year);

  if (selectedRows.length < 2) {
    showEmpty(els.lineChart, "時系列を描画するには2年以上のデータが必要です。");
    return;
  }

  const averageRows = averageByYear(state.itemCode);
  const displaySelectedRows = recentRowsThroughYear(selectedRows, state.year);
  const displayAverageRows = recentRowsThroughYear(averageRows, state.year);
  const combinedRows = [...displaySelectedRows, ...displayAverageRows];
  const width = 760;
  const height = 246;
  const pad = { top: 36, right: 58, bottom: 36, left: 58 };
  const years = combinedRows.map((row) => row.year);
  const prices = combinedRows.map((row) => row.price_yen);
  const minYear = Math.min(...years);
  const maxYear = Math.max(...years);
  const rawMin = Math.min(...prices);
  const rawMax = Math.max(...prices);
  const spread = Math.max(1, rawMax - rawMin);
  const minPrice = Math.max(0, rawMin - spread * 0.12);
  const maxPrice = rawMax + spread * 0.12;
  const xFor = (year) => pad.left + ((year - minYear) / Math.max(1, maxYear - minYear)) * (width - pad.left - pad.right);
  const yFor = (price) => height - pad.bottom - ((price - minPrice) / Math.max(1, maxPrice - minPrice)) * (height - pad.top - pad.bottom);
  const selectedLatest = displaySelectedRows[displaySelectedRows.length - 1];
  const averageLatest = displayAverageRows[displayAverageRows.length - 1];
  const prefectureName = selectedPrefecture()?.prefecture_name || "選択都道府県";
  const averagePoints = displayAverageRows.length > 1 ? linePoints(displayAverageRows, xFor, yFor) : "";
  const selectedDots = displaySelectedRows
    .map(
      (row) =>
        `<circle cx="${xFor(row.year)}" cy="${yFor(row.price_yen)}" r="3.5" fill="var(--selected)"><title>${row.year}: ${formatYen(row.price_yen)}</title></circle>`
    )
    .join("");

  els.lineChart.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      <line class="gridLine" x1="${pad.left}" y1="${pad.top}" x2="${width - pad.right}" y2="${pad.top}"></line>
      <line class="axis" x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}"></line>
      <line class="axis" x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${height - pad.bottom}"></line>
      ${averagePoints ? `<polyline class="averageTrendLine" points="${averagePoints}"></polyline>` : ""}
      <polyline class="selectedLine" points="${linePoints(displaySelectedRows, xFor, yFor)}"></polyline>
      ${selectedDots}
      <text class="tickLabel" x="${pad.left}" y="${height - 14}">${minYear}</text>
      <text class="tickLabel" x="${width - pad.right - 30}" y="${height - 14}">${maxYear}</text>
      <text class="tickLabel" x="8" y="${pad.top + 4}">${escapeSvgText(formatYen(maxPrice))}</text>
      <text class="tickLabel" x="8" y="${height - pad.bottom}">${escapeSvgText(formatYen(minPrice))}</text>
      <circle cx="${xFor(selectedLatest.year)}" cy="${yFor(selectedLatest.price_yen)}" r="5" fill="var(--selected)"></circle>
      <text class="value--selected" x="${xFor(selectedLatest.year) + 8}" y="${yFor(selectedLatest.price_yen) - 8}">${escapeSvgText(formatYen(selectedLatest.price_yen))}</text>
      ${
        averageLatest
          ? `<text class="axisLabel" x="${Math.min(width - pad.right - 84, xFor(averageLatest.year) + 8)}" y="${yFor(averageLatest.price_yen) + 18}">全国平均 ${escapeSvgText(formatYen(averageLatest.price_yen))}</text>`
          : ""
      }
      <line x1="${pad.left}" y1="16" x2="${pad.left + 24}" y2="16" stroke="var(--selected)" stroke-width="3"></line>
      <text class="axisLabel" x="${pad.left + 32}" y="20">${escapeSvgText(prefectureName)}</text>
      <line x1="${pad.left + 132}" y1="16" x2="${pad.left + 156}" y2="16" stroke="var(--accent-deep)" stroke-width="2" stroke-dasharray="6 5"></line>
      <text class="axisLabel" x="${pad.left + 164}" y="20">全国平均</text>
    </svg>
  `;
}

function appendCell(rowElement, value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  rowElement.append(cell);
}

function renderTable() {
  const rows = rankedRows(currentCapitalRows());
  els.priceTable.replaceChildren();
  if (!rows.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 6;
    td.textContent = "表示できるデータがありません。";
    tr.append(td);
    els.priceTable.append(tr);
    return;
  }
  rows.forEach((row, index) => {
    const tr = document.createElement("tr");
    appendCell(tr, `${index + 1}位`);
    appendCell(tr, `${row.year}`);
    appendCell(tr, displayItemName(row.item_name) || "-");
    appendCell(tr, row.prefecture_name || "-");
    appendCell(tr, row.area_name || "-");
    appendCell(tr, formatYen(row.price_yen));
    els.priceTable.append(tr);
  });
}

function render() {
  renderSummary();
  renderBarChart();
  renderLineChart();
  renderTable();
}

function initializeFilters() {
  const items = activeItems();
  const years = [...new Set(state.prices.map((row) => Number(row.year)).filter(Number.isFinite))].sort((a, b) => b - a);
  setOptions(els.itemSelect, items, (item) => displayItemName(item.item_name), (item) => item.item_code);
  setOptions(els.yearSelect, years, (year) => `${year}年`, (year) => year);
  setOptions(els.prefectureSelect, state.prefectures, (prefecture) => prefecture.prefecture_name, (prefecture) => prefecture.prefecture_code);

  const initial = preferredInitialSelection({ items, years, prefectures: state.prefectures });
  state.itemCode = initial.itemCode;
  state.year = initial.year;
  state.prefectureCode = initial.prefectureCode;

  els.itemSelect.value = state.itemCode || "";
  els.yearSelect.value = state.year || "";
  els.prefectureSelect.value = state.prefectureCode || "";

  els.itemSelect.addEventListener("change", () => {
    state.itemCode = els.itemSelect.value;
    render();
  });
  els.yearSelect.addEventListener("change", () => {
    state.year = Number(els.yearSelect.value);
    render();
  });
  els.prefectureSelect.addEventListener("change", () => {
    state.prefectureCode = els.prefectureSelect.value;
    render();
  });
}

async function boot() {
  try {
    const data = await loadDashboardData();
    state.manifest = data.manifest;
    state.items = data.items;
    state.prefectures = data.prefectures;
    state.prices = data.prices;
    initializeFilters();
    render();
    els.dataStatus.textContent = state.prices.length
      ? `${state.prices.length.toLocaleString("ja-JP")}件の年平均価格を読み込みました。`
      : "公開JSONはありますが、価格データはまだ生成されていません。";
  } catch (error) {
    els.dataStatus.textContent = `データ読み込みに失敗しました: ${error.message}`;
    showEmpty(els.barChart, "公開JSONを生成してから再読み込みしてください。");
    showEmpty(els.lineChart, "公開JSONを生成してから再読み込みしてください。");
  }
}

window.dashboardCalculations = {
  isValidPrice,
  currentCapitalRows,
  selectedCapitalRow,
  nationalAverage,
  rankedRows,
  selectedRank,
  previousYearRow,
  yoyChange,
  highestLowestRows,
  averageByYear,
  compactRankedRows,
  displayItemName,
  formatSignedYen,
  formatPercent,
  formatSignedPercent,
  loadDashboardData,
  preferredInitialSelection,
  recentRowsThroughYear,
};

if (!window.__dashboardTestMode) {
  boot();
}
