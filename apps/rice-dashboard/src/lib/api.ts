import { DashboardData, Item, Manifest, Prefecture, PriceRecord } from '../types';

export async function fetchDashboardData(): Promise<DashboardData> {
  const [manifestRes, itemsRes, prefecturesRes, pricesRes] = await Promise.all([
    fetch('/data/manifest.json'),
    fetch('/data/items.json'),
    fetch('/data/prefectures.json'),
    fetch('/data/prices.annual.json')
  ]);

  if (!manifestRes.ok || !itemsRes.ok || !prefecturesRes.ok || !pricesRes.ok) {
    throw new Error('データの取得に失敗しました。');
  }

  const manifest = await manifestRes.json() as Manifest;
  const items = await itemsRes.json() as Item[];
  const prefectures = await prefecturesRes.json() as Prefecture[];
  const prices = await pricesRes.json() as PriceRecord[];

  return {
    manifest,
    items,
    prefectures,
    prices
  };
}
