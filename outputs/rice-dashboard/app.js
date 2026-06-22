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
  yearRange: document.querySelector("#yearRange"),
  recordCount: document.querySelector("#recordCount"),
  activeItem: document.querySelector("#activeItem"),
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

function formatYen(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return "-";
  return `${Number(value).toLocaleString("ja-JP")}円`;
}

function setOptions(select, values, labelFn, valueFn) {
  select.innerHTML = "";
  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = valueFn(value);
    option.textContent = labelFn(value);
    select.append(option);
  });
}

function activeItems() {
  const included = state.items.filter((item) => item.include_in_dashboard);
  return included.length ? included : state.items;
}

function filteredCapitalPrices() {
  return state.prices.filter(
    (row) =>
      row.item_code === state.itemCode &&
      Number(row.year) === Number(state.year) &&
      row.is_prefectural_capital
  );
}

function selectedItem() {
  return state.items.find((item) => item.item_code === state.itemCode);
}

function renderMetrics() {
  const range = state.manifest?.year_range;
  els.yearRange.textContent = range ? `${range.start}-${range.end}` : "-";
  els.recordCount.textContent = filteredCapitalPrices().length.toLocaleString("ja-JP");
  els.activeItem.textContent = selectedItem()?.item_name || "-";
  els.updatedAt.textContent = state.manifest?.retrieved_at
    ? `取得: ${state.manifest.retrieved_at}`
    : "データ未取得";
  if (state.manifest?.source_url) els.sourceLink.href = state.manifest.source_url;
}

function renderBarChart() {
  const rows = filteredCapitalPrices()
    .filter((row) => row.price_yen !== null)
    .sort((a, b) => b.price_yen - a.price_yen);
  if (!rows.length) {
    els.barChart.innerHTML = '<div class="empty">表示できる年平均価格データがありません。<br>E_STAT_APP_IDを設定して取得スクリプトを実行してください。</div>';
    return;
  }

  const width = 920;
  const rowHeight = 22;
  const height = Math.max(320, rows.length * rowHeight + 38);
  const left = 108;
  const right = 86;
  const max = Math.max(...rows.map((row) => row.price_yen));
  const bars = rows
    .map((row, index) => {
      const y = 24 + index * rowHeight;
      const w = ((width - left - right) * row.price_yen) / max;
      const fill = row.prefecture_code === state.prefectureCode ? "var(--accent-2)" : "var(--accent)";
      return `
        <text x="0" y="${y + 13}" font-size="12" fill="#333">${row.prefecture_name}</text>
        <rect x="${left}" y="${y}" width="${w}" height="14" rx="3" fill="${fill}"></rect>
        <text x="${left + w + 8}" y="${y + 12}" font-size="12" fill="#555">${formatYen(row.price_yen)}</text>
      `;
    })
    .join("");
  els.barChart.innerHTML = `<svg viewBox="0 0 ${width} ${height}" aria-hidden="true">${bars}</svg>`;
}

function renderLineChart() {
  const rows = state.prices
    .filter(
      (row) =>
        row.item_code === state.itemCode &&
        row.prefecture_code === state.prefectureCode &&
        row.is_prefectural_capital &&
        row.price_yen !== null
    )
    .sort((a, b) => a.year - b.year);
  if (rows.length < 2) {
    els.lineChart.innerHTML = '<div class="empty">時系列を描画するには2年以上のデータが必要です。</div>';
    return;
  }

  const width = 920;
  const height = 260;
  const pad = { top: 24, right: 36, bottom: 38, left: 62 };
  const years = rows.map((row) => row.year);
  const prices = rows.map((row) => row.price_yen);
  const minYear = Math.min(...years);
  const maxYear = Math.max(...years);
  const minPrice = Math.min(...prices);
  const maxPrice = Math.max(...prices);
  const xFor = (year) => pad.left + ((year - minYear) / Math.max(1, maxYear - minYear)) * (width - pad.left - pad.right);
  const yFor = (price) => height - pad.bottom - ((price - minPrice) / Math.max(1, maxPrice - minPrice)) * (height - pad.top - pad.bottom);
  const points = rows.map((row) => `${xFor(row.year)},${yFor(row.price_yen)}`).join(" ");
  const dots = rows
    .map((row) => `<circle cx="${xFor(row.year)}" cy="${yFor(row.price_yen)}" r="3.5" fill="var(--accent-2)"><title>${row.year}: ${formatYen(row.price_yen)}</title></circle>`)
    .join("");

  els.lineChart.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" aria-hidden="true">
      <line x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}" stroke="#d8d5ca"></line>
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${height - pad.bottom}" stroke="#d8d5ca"></line>
      <polyline points="${points}" fill="none" stroke="var(--accent)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"></polyline>
      ${dots}
      <text x="${pad.left}" y="${height - 10}" font-size="12" fill="#65635c">${minYear}</text>
      <text x="${width - pad.right - 36}" y="${height - 10}" font-size="12" fill="#65635c">${maxYear}</text>
      <text x="8" y="${pad.top + 4}" font-size="12" fill="#65635c">${formatYen(maxPrice)}</text>
      <text x="8" y="${height - pad.bottom}" font-size="12" fill="#65635c">${formatYen(minPrice)}</text>
    </svg>
  `;
}

function renderTable() {
  const rows = filteredCapitalPrices().sort((a, b) => a.prefecture_code.localeCompare(b.prefecture_code));
  els.priceTable.innerHTML = rows
    .map(
      (row) => `
        <tr>
          <td>${row.year}</td>
          <td>${row.item_name}</td>
          <td>${row.prefecture_name}</td>
          <td>${row.area_name}</td>
          <td>${formatYen(row.price_yen)}</td>
        </tr>
      `
    )
    .join("");
}

function render() {
  renderMetrics();
  renderBarChart();
  renderLineChart();
  renderTable();
}

function initializeFilters() {
  const items = activeItems();
  const years = [...new Set(state.prices.map((row) => row.year))].sort((a, b) => b - a);
  setOptions(els.itemSelect, items, (item) => `${item.item_code} ${item.item_name || "未検出"}`, (item) => item.item_code);
  setOptions(els.yearSelect, years, (year) => `${year}年`, (year) => year);
  setOptions(els.prefectureSelect, state.prefectures, (pref) => pref.prefecture_name, (pref) => pref.prefecture_code);

  state.itemCode = items[0]?.item_code || null;
  state.year = years[0] || null;
  state.prefectureCode = state.prefectures.find((pref) => pref.prefecture_code === "13")?.prefecture_code || state.prefectures[0]?.prefecture_code || null;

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
    state.manifest = await loadJson("./data/manifest.json");
    const [items, prefectures, prices] = await Promise.all([
      loadJson("./data/items.json"),
      loadJson("./data/prefectures.json"),
      loadJson("./data/prices.annual.json"),
    ]);
    state.items = items;
    state.prefectures = prefectures;
    state.prices = prices;
    initializeFilters();
    render();
    els.dataStatus.textContent = state.prices.length
      ? `${state.prices.length.toLocaleString("ja-JP")}件の年平均価格を読み込みました。`
      : "公開JSONはありますが、価格データはまだ生成されていません。";
  } catch (error) {
    els.dataStatus.textContent = `データ読み込みに失敗しました: ${error.message}`;
    els.barChart.innerHTML = '<div class="empty">公開JSONを生成してから再読み込みしてください。</div>';
    els.lineChart.innerHTML = '<div class="empty">公開JSONを生成してから再読み込みしてください。</div>';
  }
}

boot();
