import Ajv2020 from 'ajv/dist/2020';
import { publicDataSchema, type PublicPayload } from '../generated/public-data';
import type { DashboardData } from '../types';

const ajv = new Ajv2020({ allErrors: true, strict: false });
const validatePublicPayload = ajv.compile<PublicPayload>(publicDataSchema);

function pathFromInstancePath(instancePath: string): string {
  if (!instancePath) return '$';
  return instancePath
    .split('/')
    .filter(Boolean)
    .map((part) => part.replaceAll('~1', '/').replaceAll('~0', '~'))
    .join('.');
}

function validationErrorMessage(): string {
  const errors = validatePublicPayload.errors ?? [];
  return errors
    .map((error) => {
      const path =
        error.keyword === 'additionalProperties' && typeof error.params.additionalProperty === 'string'
          ? [pathFromInstancePath(error.instancePath), error.params.additionalProperty].filter((part) => part !== '$').join('.')
          : pathFromInstancePath(error.instancePath);
      return `${path}: ${error.message ?? 'invalid value'}`;
    })
    .join('; ');
}

export async function fetchDashboardData(): Promise<DashboardData> {
  const [manifestRes, itemsRes, prefecturesRes, representativeAreasRes, pricesRes] = await Promise.all([
    fetch('/data/manifest.json'),
    fetch('/data/items.json'),
    fetch('/data/prefectures.json'),
    fetch('/data/representative_areas.json'),
    fetch('/data/prices.annual.json')
  ]);

  if (!manifestRes.ok || !itemsRes.ok || !prefecturesRes.ok || !representativeAreasRes.ok || !pricesRes.ok) {
    throw new Error('データの取得に失敗しました。');
  }

  const payload = {
    manifest: await manifestRes.json(),
    items: await itemsRes.json(),
    prefectures: await prefecturesRes.json(),
    representative_areas: await representativeAreasRes.json(),
    prices_annual: await pricesRes.json(),
  };

  if (!validatePublicPayload(payload)) {
    throw new Error(`公開JSONの形式が不正です: ${validationErrorMessage()}`);
  }

  return {
    manifest: payload.manifest,
    items: payload.items,
    prefectures: payload.prefectures,
    representativeAreas: payload.representative_areas,
    prices: payload.prices_annual
  };
}
