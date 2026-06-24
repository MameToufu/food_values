import { useEffect, useMemo, useState } from 'react';
import {
  availableYears,
  buildDashboardViewModel,
  dashboardItems,
  displayItemName,
  displayPrefectureName,
  preferredInitialSelection,
} from '../lib/dashboardCalculations';
import { fetchDashboardData } from '../lib/api';
import { formatRatio } from '../lib/utils';
import { DashboardData } from '../types';
import { DataTable } from './DataTable';
import { KpiCard } from './KpiCard';
import { PrefectureRankingChart } from './PrefectureRankingChart';
import { PriceTrendChart } from './PriceTrendChart';
import { safeEstatSourceUrl } from '../lib/sourceUrl';

export function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Filters
  const [selectedItem, setSelectedItem] = useState<string>('');
  const [selectedYear, setSelectedYear] = useState<number>(0);
  const [selectedPref, setSelectedPref] = useState<string>('');

  useEffect(() => {
    fetchDashboardData()
      .then((d) => {
        setData(d);
        const initial = preferredInitialSelection({
          items: dashboardItems(d.items),
          years: availableYears(d),
          prefectures: d.prefectures,
          defaultPrefectureCode: d.manifest.default_prefecture_code,
        });
        setSelectedItem(initial.itemCode ?? '');
        setSelectedYear(initial.year ?? 0);
        setSelectedPref(initial.prefectureCode ?? '');
        setLoading(false);
      })
      .catch((e) => {
        setError(e.message);
        setLoading(false);
      });
  }, []);

  const calculatedData = useMemo(() => {
    if (!data || !selectedItem || !selectedYear || !selectedPref) return null;
    return buildDashboardViewModel(data, selectedItem, selectedYear, selectedPref);
  }, [data, selectedItem, selectedYear, selectedPref]);

  if (loading) {
    return (
      <div role="status" aria-live="polite" className="min-h-screen flex flex-col items-center justify-center bg-slate-50 text-slate-600 gap-3">
        <div className="w-6 h-6 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" aria-hidden="true"></div>
        <p className="text-sm font-medium">データを読み込んでいます</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div role="alert" className="min-h-screen flex flex-col items-center justify-center bg-slate-50 text-slate-900 gap-3">
        <div className="text-red-500 font-bold text-lg">データの読み込みに失敗しました</div>
        <p className="text-sm text-slate-600">時間をおいて再度お試しください。（詳細: {error}）</p>
      </div>
    );
  }

  const itemsOptions = dashboardItems(data.items);
  const yearsOptions = availableYears(data);
  const sourceUrl = safeEstatSourceUrl(data.manifest.source_url);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans">
      {/* Header */}
      <header className="flex flex-col sm:flex-row justify-between items-start sm:items-center px-4 sm:px-8 py-4 bg-white border-b border-slate-200">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-800">米価格ダッシュボード</h1>
          <p className="text-xs text-slate-500 mt-1">
            e-Stat 小売物価統計調査 (統計表ID: {data.manifest.stats_data_id}) | 最終更新: {new Date(data.manifest.retrieved_at).toLocaleDateString('ja-JP')}
          </p>
        </div>
        <div className="flex gap-4 mt-2 sm:mt-0">
          <div className="flex flex-col sm:items-end">
            <span className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold">Data Source</span>
            {sourceUrl ? (
              <a href={sourceUrl} target="_blank" rel="noopener noreferrer" className="text-xs text-blue-600 hover:underline transition-colors">
                e-Stat 公式サイト
              </a>
            ) : (
              <span className="text-xs text-slate-500">e-Stat 公式サイト</span>
            )}
          </div>
        </div>
      </header>

      {/* Filter Bar */}
      <nav className="grid grid-cols-1 sm:flex sm:flex-row sm:flex-wrap items-stretch sm:items-center gap-4 sm:gap-6 px-4 sm:px-8 py-3 bg-white border-b border-slate-200">
        <div className="flex flex-col sm:flex-row sm:items-center gap-1.5 sm:gap-2">
          <label htmlFor="item-select" className="text-sm font-medium text-slate-700">品目</label>
          <select
            id="item-select"
            value={selectedItem}
            onChange={(e) => setSelectedItem(e.target.value)}
            className="w-full sm:w-auto px-3 py-1.5 bg-slate-100 border border-slate-300 rounded text-sm font-medium text-slate-800 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500 focus:ring-opacity-50 transition-colors cursor-pointer"
          >
            {itemsOptions.map(item => (
              <option key={item.item_code} value={item.item_code}>
                {displayItemName(item.item_name ?? item.item_code)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col sm:flex-row sm:items-center gap-1.5 sm:gap-2">
          <label htmlFor="year-select" className="text-sm font-medium text-slate-700">年</label>
          <select
            id="year-select"
            value={selectedYear}
            onChange={(e) => setSelectedYear(Number(e.target.value))}
            className="w-full sm:w-auto px-3 py-1.5 bg-slate-100 border border-slate-300 rounded text-sm font-medium text-slate-800 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500 focus:ring-opacity-50 transition-colors cursor-pointer"
          >
            {yearsOptions.map(year => (
              <option key={year} value={year}>{year}年</option>
            ))}
          </select>
        </div>
        <div className="flex flex-col sm:flex-row sm:items-center gap-1.5 sm:gap-2">
          <label htmlFor="pref-select" className="text-sm font-medium text-slate-700">都道府県</label>
          <select
            id="pref-select"
            value={selectedPref}
            onChange={(e) => setSelectedPref(e.target.value)}
            className="w-full sm:w-auto px-3 py-1.5 bg-indigo-600 border border-indigo-700 rounded text-sm font-medium text-white outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-400 focus:ring-offset-1 transition-colors cursor-pointer"
          >
            {data.prefectures.map(pref => (
              <option key={pref.prefecture_code} value={pref.prefecture_code} className="bg-white text-slate-800">
                {displayPrefectureName(pref)}
              </option>
            ))}
          </select>
        </div>
        <div className="ml-auto mt-2 sm:mt-0 w-full sm:w-auto">
          <span className="text-xs text-slate-500 block text-right">※価格は都道府県代表地点の小売価格（5kg相当）</span>
        </div>
      </nav>

      {calculatedData && (
        <main className="flex-1 flex flex-col gap-6 p-4 sm:p-8">
          {/* KPIs */}
          <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <KpiCard
              title={`${calculatedData.prefName}の小売価格`}
              value={
                <div className="flex items-baseline gap-2">
                  <span>{calculatedData.currentPrice !== null ? calculatedData.currentPrice.toLocaleString() : '-'}</span>
                  {calculatedData.currentPrice !== null && <span className="text-sm text-slate-500 font-medium font-sans tracking-normal">円</span>}
                </div>
              }
              valueClassName="text-slate-800"
              subtitle={
                <div className="flex flex-col gap-1 mt-1 text-xs">
                  <div className="flex items-center gap-1.5">
                    <span className="text-slate-500">前年比:</span>
                    <span className={`font-medium ${calculatedData.yoyDiff !== null && calculatedData.yoyDiff > 0 ? 'text-orange-600' : calculatedData.yoyDiff !== null && calculatedData.yoyDiff < 0 ? 'text-blue-600' : 'text-slate-700'}`}>
                      {calculatedData.yoyDiff !== null ? (
                        <>
                          {calculatedData.yoyDiff > 0 ? `+${calculatedData.yoyDiff.toLocaleString()}` : calculatedData.yoyDiff.toLocaleString()}円
                          <span className="font-mono ml-1">({formatRatio(calculatedData.yoyRatio)})</span>
                        </>
                      ) : '-'}
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span className="text-slate-500">全国平均比:</span>
                    <span className={`font-medium ${calculatedData.diffFromAvg !== null && calculatedData.diffFromAvg > 0 ? 'text-emerald-600' : calculatedData.diffFromAvg !== null && calculatedData.diffFromAvg < 0 ? 'text-blue-600' : 'text-slate-700'}`}>
                      {calculatedData.diffFromAvg !== null ? (
                        <>
                          {calculatedData.diffFromAvg > 0 ? `+${Math.round(calculatedData.diffFromAvg).toLocaleString()}` : Math.round(calculatedData.diffFromAvg).toLocaleString()}円
                          <span className="font-mono ml-1">({formatRatio(calculatedData.ratioFromAvg)})</span>
                        </>
                      ) : '-'}
                    </span>
                  </div>
                </div>
              }
            />
            <KpiCard
              title="全国の平均価格"
              value={
                <div className="flex items-baseline gap-2">
                  <span>{calculatedData.nationalAvg !== null ? Math.round(calculatedData.nationalAvg).toLocaleString() : '-'}</span>
                  {calculatedData.nationalAvg !== null && <span className="text-sm text-slate-500 font-medium font-sans tracking-normal">円</span>}
                </div>
              }
              valueClassName="text-slate-800"
              subtitle={
                <div className="flex items-center gap-1.5 mt-1 text-xs">
                  <span className="text-slate-500">前年比:</span>
                  <span className={`font-medium ${calculatedData.nationalAvgYoyDiff !== null && calculatedData.nationalAvgYoyDiff > 0 ? 'text-orange-600' : calculatedData.nationalAvgYoyDiff !== null && calculatedData.nationalAvgYoyDiff < 0 ? 'text-blue-600' : 'text-slate-700'}`}>
                    {calculatedData.nationalAvgYoyDiff !== null ? (
                      <>
                        {calculatedData.nationalAvgYoyDiff > 0 ? `+${Math.round(calculatedData.nationalAvgYoyDiff).toLocaleString()}` : Math.round(calculatedData.nationalAvgYoyDiff).toLocaleString()}円
                        <span className="font-mono ml-1">({formatRatio(calculatedData.nationalAvgYoyRatio)})</span>
                      </>
                    ) : '-'}
                  </span>
                </div>
              }
            />
            <KpiCard
              title="全国の最高・最安値"
              value={
                <div className="flex flex-col gap-2 text-base font-normal">
                  <div className="flex justify-between items-center bg-orange-50 border border-orange-100 px-2.5 py-1.5 rounded-md">
                    <span className="text-orange-700 text-xs font-bold px-1.5 py-0.5 bg-orange-200/50 rounded">最高</span>
                    <span className="text-sm font-bold text-orange-900">{calculatedData.highestPref?.prefecture_name?.replace(/(都|府|県)$/, '') || '-'}</span>
                    <div className="flex items-baseline gap-0.5">
                      <span className="font-mono text-sm text-orange-900 font-bold">{calculatedData.highestPref?.price_yen ? Math.round(calculatedData.highestPref.price_yen).toLocaleString() : '-'}</span>
                      {calculatedData.highestPref?.price_yen && <span className="text-[10px] text-orange-800 font-bold">円</span>}
                    </div>
                  </div>
                  <div className="flex justify-between items-center bg-blue-50 border border-blue-100 px-2.5 py-1.5 rounded-md">
                    <span className="text-blue-700 text-xs font-bold px-1.5 py-0.5 bg-blue-200/50 rounded">最安</span>
                    <span className="text-sm font-bold text-blue-900">{calculatedData.lowestPref?.prefecture_name?.replace(/(都|府|県)$/, '') || '-'}</span>
                    <div className="flex items-baseline gap-0.5">
                      <span className="font-mono text-sm text-blue-900 font-bold">{calculatedData.lowestPref?.price_yen ? Math.round(calculatedData.lowestPref.price_yen).toLocaleString() : '-'}</span>
                      {calculatedData.lowestPref?.price_yen && <span className="text-[10px] text-blue-800 font-bold">円</span>}
                    </div>
                  </div>
                </div>
              }
              valueClassName=""
            />
            <KpiCard
              title="全国の価格順位"
              value={
                <div className="flex items-baseline gap-1">
                  <span className="text-xs text-slate-400 font-sans font-normal tracking-normal">高い順 </span>
                  <span className="text-3xl font-mono font-bold text-slate-800">{calculatedData.selectedRank > 0 ? calculatedData.selectedRank : '-'}</span>
                  <span className="text-sm text-slate-500 font-medium font-sans tracking-normal">/ {calculatedData.ranking.length} 位</span>
                </div>
              }
              valueClassName="text-slate-800"
            />
          </section>

          {/* Charts */}
          <section className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 min-h-0">
            <div className="lg:col-span-7">
              <PrefectureRankingChart data={calculatedData.ranking} averagePrice={calculatedData.nationalAvg} />
            </div>
            <div className="lg:col-span-5">
              <PriceTrendChart data={calculatedData.trendData} prefName={calculatedData.prefName} />
            </div>
          </section>

          {/* Table */}
          <section className="h-[280px]">
            <DataTable data={calculatedData.tableData} selectedYear={selectedYear} />
          </section>
        </main>
      )}

      {/* Footer */}
      <footer className="px-4 sm:px-8 py-3 border-t border-slate-200 bg-white flex flex-col sm:flex-row justify-between items-center gap-2">
        <p className="text-[10px] text-slate-400 text-center sm:text-left">
          ※本ダッシュボードの「全国平均」は47都道府県代表地点の単純平均です。人口加重平均ではありません。
        </p>
        <p className="text-[10px] text-slate-500 font-medium italic">
          Rice Dashboard v2.0.0
        </p>
      </footer>
    </div>
  );
}
