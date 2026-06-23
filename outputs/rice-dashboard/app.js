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
  selectedPriceLabel: document.querySelector("#selectedPriceLabel"),
  selectedPrice: document.querySelector("#selectedPrice"),
  selectedPriceSub: document.querySelector("#selectedPriceSub"),
  selectedPriceDelta: document.querySelector("#selectedPriceDelta"),
  nationalRank: document.querySelector("#nationalRank"),
  nationalRankSub: document.querySelector("#nationalRankSub"),
  yoyDelta: document.querySelector("#yoyDelta"),
  yoyDeltaSub: document.querySelector("#yoyDeltaSub"),
  highestPrice: document.querySelector("#highestPrice"),
  highestPriceSub: document.querySelector("#highestPriceSub"),
  lowestPrice: document.querySelector("#lowestPrice"),
  lowestPriceSub: document.querySelector("#lowestPriceSub"),
  barTitle: document.querySelector("#barTitle"),
  barDescription: document.querySelector("#barDescription"),
  lineTitle: document.querySelector("#lineTitle"),
  lineDescription: document.querySelector("#lineDescription"),
  selectedLegendLabel: document.querySelector("#selectedLegendLabel"),
  tableDescription: document.querySelector("#tableDescription"),
  barChart: document.querySelector("#barChart"),
  lineChart: document.querySelector("#lineChart"),
  tableBodyWrap: document.querySelector(".tableBodyWrap"),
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

function trendRowsForPrefecture(rows, itemCode, prefectureCode, selectedYear, count = 5) {
  const trendRows = rows
    .filter(
      (row) =>
        row.item_code === itemCode &&
        row.prefecture_code === prefectureCode &&
        row.is_prefectural_capital === true &&
        Number(row.year) <= Number(selectedYear) &&
        isValidPrice(row.price_yen)
    )
    .map((row) => ({ ...row, year: Number(row.year), price_yen: priceValue(row) }))
    .sort((a, b) => a.year - b.year);
  const rowsByYear = new Map(trendRows.map((row) => [row.year, row]));

  return trendRows
    .slice(-count)
    .reverse()
    .map((row) => {
      const previous = rowsByYear.get(row.year - 1) || null;
      const yoy = yoyChange(row, previous);
      return {
        ...row,
        yoy_diff: yoy.diff,
        yoy_percent: yoy.percent,
        previous_price_yen: previous?.price_yen ?? null,
      };
    });
}

function tableRowsForPrefecture(rows, itemCode, prefectureCode) {
  const tableRows = rows
    .filter(
      (row) =>
        row.item_code === itemCode &&
        row.prefecture_code === prefectureCode &&
        row.is_prefectural_capital === true &&
        isValidPrice(row.price_yen)
    )
    .map((row) => ({ ...row, year: Number(row.year), price_yen: priceValue(row) }))
    .sort((a, b) => a.year - b.year);
  const rowsByYear = new Map(tableRows.map((row) => [row.year, row]));

  return tableRows.reverse().map((row) => {
    const previous = rowsByYear.get(row.year - 1) || null;
    const yoy = yoyChange(row, previous);
    return {
      ...row,
      yoy_diff: yoy.diff,
      yoy_percent: yoy.percent,
      previous_price_yen: previous?.price_yen ?? null,
    };
  });
}

function tableInitialTopIndex(rows, selectedYear, visibleRows = 6) {
  const selectedIndex = rows.findIndex((row) => Number(row.year) === Number(selectedYear));
  if (selectedIndex < 0) return 0;
  return Math.max(0, selectedIndex - Math.max(0, visibleRows - 1));
}

function tableBodyScrollTop(rowOffsetTop, bodyOffsetTop) {
  return Math.max(0, Math.round(Number(rowOffsetTop) - Number(bodyOffsetTop)));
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

function formatShortYear(year) {
  return `'${String(Number(year) % 100).padStart(2, "0")}`;
}

function prefectureLegendLabel(prefecture) {
  return prefecture?.prefecture_name || "選択都道府県";
}

function chartTicks(minValue, maxValue, count = 5) {
  const tickCount = Math.max(2, count);
  const rawRange = Math.max(1, Number(maxValue) - Number(minValue));
  const targetStep = rawRange / (tickCount - 1);
  const magnitude = 10 ** Math.floor(Math.log10(targetStep));
  const normalized = targetStep / magnitude;
  const step =
    (normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10) * magnitude;
  const halfStep = step / 2;
  let minTick = Math.floor(Number(minValue) / halfStep) * halfStep;
  while (minTick + step * (tickCount - 1) < Number(maxValue)) {
    minTick += halfStep;
  }
  return Array.from({ length: tickCount }, (_, index) => Math.round(minTick + step * index));
}

function niceStep(rawStep) {
  const safeStep = Math.max(1, Number(rawStep));
  const magnitude = 10 ** Math.floor(Math.log10(safeStep));
  const normalized = safeStep / magnitude;
  return (normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10) * magnitude;
}

function chartValueTicks(values, count = 5) {
  const tickCount = Math.max(2, count);
  const numbers = values.map(Number).filter(Number.isFinite);
  if (!numbers.length) return chartTicks(0, 1, tickCount);

  const minValue = Math.min(...numbers);
  const maxValue = Math.max(...numbers);
  const valueRange = Math.max(1, maxValue - minValue);
  const padding = Math.max(100, valueRange * 0.1);
  const paddedMin = minValue - padding;
  const paddedMax = maxValue + padding;
  const step = niceStep((paddedMax - paddedMin) / (tickCount - 1));
  let minTick = Math.floor(paddedMin / step) * step;
  let maxTick = minTick + step * (tickCount - 1);

  while (maxTick < paddedMax) {
    minTick += step;
    maxTick = minTick + step * (tickCount - 1);
  }
  while (minTick > paddedMin) {
    minTick -= step;
    maxTick = minTick + step * (tickCount - 1);
  }

  return Array.from({ length: tickCount }, (_, index) => Math.round(minTick + step * index));
}

function setText(element, value) {
  element.textContent = value;
}

function setDeltaClass(element, value) {
  element.classList.remove("deltaPlus", "deltaMinus");
  const className = deltaClassNameForValue(value);
  if (className) element.classList.add(className);
}

function deltaClassNameForValue(value) {
  if (!isValidPrice(value) || Number(value) === 0) return "";
  return Number(value) > 0 ? "deltaPlus" : "deltaMinus";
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
  const prefectureName = prefectureLegendLabel(selectedPrefecture());
  const selectedPrice = current ? priceValue(current) : null;
  const averageDelta = current && isValidPrice(average) ? selectedPrice - average : null;
  const averageDeltaPercent = isValidPrice(averageDelta) && average ? (averageDelta / average) * 100 : null;

  setText(els.selectedPriceLabel, `${prefectureName}の平均価格`);
  setText(els.selectedPrice, formatYen(selectedPrice));
  setText(els.selectedPriceSub, isValidPrice(average) ? `全国平均 ${formatYen(average)}` : "全国平均データなし");
  setText(
    els.selectedPriceDelta,
    isValidPrice(averageDelta) ? `${formatSignedYen(averageDelta)} (${formatSignedPercent(averageDeltaPercent)})` : "-"
  );
  setDeltaClass(els.selectedPriceDelta, averageDelta);

  setText(els.nationalRank, rank ? `${rank.rank}位` : "-");
  setText(els.nationalRankSub, rank ? `/ ${rank.total}都道府県` : "価格が高い順");

  setText(els.yoyDelta, isValidPrice(yoy.diff) ? `${formatSignedYen(yoy.diff)}（${formatSignedPercent(yoy.percent)}）` : "-");
  setText(els.yoyDeltaSub, yoy.previous ? `${Number(state.year) - 1}年: ${formatYen(yoy.previous.price_yen)}` : "前年データなし");
  setDeltaClass(els.yoyDelta, yoy.diff);

  setText(els.highestPrice, highest ? formatYen(highest.price_yen) : "-");
  setText(els.highestPriceSub, highest ? highest.prefecture_name : "データなし");
  setText(els.lowestPrice, lowest ? formatYen(lowest.price_yen) : "-");
  setText(els.lowestPriceSub, lowest ? lowest.prefecture_name : "データなし");
  setText(els.barTitle, `都道府県別 価格比較 (${state.year || "-"}年)`);
  setText(els.barDescription, `${itemName}の県庁所在地価格を高い順に比較します。`);
  setText(els.lineTitle, `${prefectureName}の価格推移`);
  setText(els.lineDescription, `${prefectureName}と全国平均の年平均価格推移です。`);
  setText(els.selectedLegendLabel, prefectureName);
  els.lineChart.setAttribute("aria-label", `${prefectureName}と全国平均の時系列グラフ`);
  setText(els.tableDescription, `${prefectureName}の${itemName}を新しい年から表示します。`);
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
  const entries = compactRankedRows(rows, state.prefectureCode, { topCount: 3, bottomCount: 2 });
  const width = 780;
  const rowHeight = 34;
  const top = 46;
  const bottom = 44;
  const height = entries.length * rowHeight + top + bottom;
  const left = 132;
  const right = 88;
  const plotWidth = width - left - right;
  const rawMax = Math.max(...rows.map(priceValue), average || 0);
  const rawMin = Math.min(...rows.map(priceValue));
  const minAxis = Math.max(0, Math.floor(Math.max(0, rawMin - 250) / 500) * 500);
  const maxValue = Math.ceil((rawMax + 100) / 500) * 500;
  const range = Math.max(1, maxValue - minAxis);
  const xFor = (price) => left + ((price - minAxis) / range) * plotWidth;
  const avgX = average ? xFor(average) : null;
  const ticks = Array.from({ length: 5 }, (_, index) => minAxis + (range / 4) * index);

  const bars = entries
    .map((entry, index) => {
      const { row, rank, isSelected } = entry;
      const y = top + index * rowHeight;
      const label = `${rank}位 ${row.prefecture_name}`;
      const barWidth = Math.max(2, xFor(priceValue(row)) - left);
      const labelClass = isSelected ? "label--selected" : "barLabel";
      const valueClass = isSelected ? "value--selected" : "barLabel";
      const barClass = isSelected ? "bar--selected" : "bar";
      return `
        ${isSelected ? `<rect class="barHighlight" x="0" y="${y - 4}" width="${width}" height="28" rx="4"></rect>` : ""}
        <text class="${labelClass}" x="${left - 12}" y="${y + 14}" text-anchor="end">${escapeSvgText(label)}</text>
        <rect class="${barClass}" x="${left}" y="${y + 3}" width="${barWidth}" height="${isSelected ? 16 : 13}" rx="2"></rect>
        <text class="${valueClass}" x="${left + barWidth + 8}" y="${y + 15}">${escapeSvgText(formatYen(row.price_yen))}</text>
      `;
    })
    .join("");

  const gridLines = ticks
    .map((tick) => {
      const x = xFor(tick);
      return `<line class="barGuide" x1="${x}" y1="8" x2="${x}" y2="${height - 30}"></line>`;
    })
    .join("");
  const tickLabels = ticks
    .map((tick) => `<text class="axisLabel" x="${xFor(tick)}" y="${height - 10}" text-anchor="middle">${escapeSvgText(formatYen(tick))}</text>`)
    .join("");
  const averageLine = avgX
    ? `
      <line class="averageLine" x1="${avgX}" y1="8" x2="${avgX}" y2="${height - 30}"></line>
      <rect class="averageLabelBackground" x="${Math.min(width - right - 104, Math.max(left + 8, avgX + 8))}" y="12" width="104" height="20" rx="4"></rect>
      <text class="axisLabel averageLabel" x="${Math.min(width - right - 98, Math.max(left + 14, avgX + 14))}" y="26">全国平均 ${escapeSvgText(formatYen(average))}</text>
    `
    : "";

  els.barChart.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      ${gridLines}
      <line class="axis" x1="${left}" y1="${height - 30}" x2="${width - right + 20}" y2="${height - 30}"></line>
      ${averageLine}
      ${bars}
      ${tickLabels}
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
  const height = 420;
  const pad = { top: 58, right: 92, bottom: 58, left: 74 };
  const years = combinedRows.map((row) => row.year);
  const prices = combinedRows.map((row) => row.price_yen);
  const minYear = Math.min(...years);
  const maxYear = Math.max(...years);
  const ticks = chartValueTicks(prices, 5);
  const minPrice = ticks[0];
  const maxPrice = ticks[ticks.length - 1];
  const xFor = (year) => pad.left + ((year - minYear) / Math.max(1, maxYear - minYear)) * (width - pad.left - pad.right);
  const yFor = (price) => height - pad.bottom - ((price - minPrice) / Math.max(1, maxPrice - minPrice)) * (height - pad.top - pad.bottom);
  const averagePoints = displayAverageRows.length > 1 ? linePoints(displayAverageRows, xFor, yFor) : "";
  const gridLines = ticks
    .map((tick) => {
      const y = yFor(tick);
      return `
        <line class="gridLine" x1="${pad.left}" y1="${y}" x2="${width - pad.right}" y2="${y}"></line>
        <text class="tickLabel" x="${pad.left - 12}" y="${y + 4}" text-anchor="end">${escapeSvgText(Math.round(tick).toLocaleString("ja-JP"))}</text>
      `;
    })
    .join("");
  const yearLabels = displaySelectedRows
    .map((row) => `<text class="tickLabel" x="${xFor(row.year)}" y="${height - 14}" text-anchor="middle">${formatShortYear(row.year)}</text>`)
    .join("");
  const selectedDots = displaySelectedRows
    .map((row, index) => {
      const x = xFor(row.year);
      const y = yFor(row.price_yen);
      const labelX = Math.min(width - pad.right - 26, Math.max(pad.left + 8, x + (index === displaySelectedRows.length - 1 ? -4 : 0)));
      const labelAnchor = index === displaySelectedRows.length - 1 ? "end" : "middle";
      return `
        <circle cx="${x}" cy="${y}" r="3.5" fill="var(--selected)"><title>${row.year}: ${formatYen(row.price_yen)}</title></circle>
        <text class="value--selected trendValueLabel" x="${labelX}" y="${y - 9}" text-anchor="${labelAnchor}">${escapeSvgText(Math.round(row.price_yen).toLocaleString("ja-JP"))}</text>
      `;
    })
    .join("");

  els.lineChart.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      ${gridLines}
      <line class="axis" x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}"></line>
      <line class="axis" x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${height - pad.bottom}"></line>
      ${averagePoints ? `<polyline class="averageTrendLine" points="${averagePoints}"></polyline>` : ""}
      <polyline class="selectedLine" points="${linePoints(displaySelectedRows, xFor, yFor)}"></polyline>
      ${selectedDots}
      ${yearLabels}
    </svg>
  `;
}

function appendCell(rowElement, value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = value;
  if (className) cell.className = className;
  rowElement.append(cell);
}

function renderTable({ scrollToSelection = false } = {}) {
  const rows = tableRowsForPrefecture(state.prices, state.itemCode, state.prefectureCode);
  const itemName = displayItemName(selectedItem()?.item_name) || "-";
  const prefectureName = selectedPrefecture()?.prefecture_name || "-";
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
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    appendCell(tr, `${row.year}`);
    appendCell(tr, displayItemName(row.item_name) || itemName);
    appendCell(tr, row.prefecture_name || prefectureName);
    appendCell(tr, row.area_name || "-");
    appendCell(tr, formatYen(row.price_yen), "numberCell");
    appendCell(
      tr,
      isValidPrice(row.yoy_percent) ? formatSignedPercent(row.yoy_percent) : "-",
      isValidPrice(row.yoy_diff) && Number(row.yoy_diff) !== 0 ? (Number(row.yoy_diff) > 0 ? "deltaPlus numberCell" : "deltaMinus numberCell") : "numberCell"
    );
    els.priceTable.append(tr);
  });
  const topIndex = tableInitialTopIndex(rows, state.year);
  const topRow = els.priceTable.children[topIndex];
  if (scrollToSelection) {
    els.tableBodyWrap.scrollTop = topRow ? tableBodyScrollTop(topRow.offsetTop, els.priceTable.offsetTop) : 0;
  }
}

function render(options = {}) {
  renderSummary();
  renderBarChart();
  renderLineChart();
  renderTable(options);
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
    render({ scrollToSelection: true });
  });
  els.yearSelect.addEventListener("change", () => {
    state.year = Number(els.yearSelect.value);
    render({ scrollToSelection: true });
  });
  els.prefectureSelect.addEventListener("change", () => {
    state.prefectureCode = els.prefectureSelect.value;
    render({ scrollToSelection: true });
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
  formatShortYear,
  prefectureLegendLabel,
  chartTicks,
  chartValueTicks,
  loadDashboardData,
  preferredInitialSelection,
  recentRowsThroughYear,
  trendRowsForPrefecture,
  tableRowsForPrefecture,
  tableInitialTopIndex,
  tableBodyScrollTop,
  deltaClassNameForValue,
};

if (!window.__dashboardTestMode) {
  boot();
}
