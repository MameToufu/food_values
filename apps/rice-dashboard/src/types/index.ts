export type {
  Item,
  Manifest,
  Prefecture,
  PriceRecord,
  PublicPayload,
  RepresentativeArea,
} from "../generated/public-data";

import type { Item, Manifest, Prefecture, PriceRecord, RepresentativeArea } from "../generated/public-data";

export interface DashboardData {
  manifest: Manifest;
  items: Item[];
  prefectures: Prefecture[];
  representativeAreas: RepresentativeArea[];
  prices: PriceRecord[];
}
