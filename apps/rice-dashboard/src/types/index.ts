export interface Manifest {
  schema_version: string;
  retrieved_at: string;
  generated_at: string;
  stats_data_id: string;
  source_table_name: string;
  source_url: string;
  default_prefecture_code: string;
  target_items: string[];
  year_range: { start: number; end: number };
  record_count: number;
  files?: Record<string, string>;
  notes?: string[];
}

export interface Item {
  item_code: string;
  item_name: string;
  validation_status: string;
  is_primary_target: boolean;
  include_in_dashboard: boolean;
}

export interface Prefecture {
  prefecture_code: string;
  prefecture_name: string;
  capital_city: string;
  current_representative_area_code: string;
}

export interface PriceRecord {
  source_stats_data_id: string;
  source_table_name: string;
  item_code: string;
  item_name: string;
  area_code: string;
  area_name: string;
  prefecture_code: string;
  prefecture_name: string;
  year: number;
  period_type: string;
  price_yen: number | null;
  unit: string;
  is_prefectural_capital: boolean;
}

export interface DashboardData {
  manifest: Manifest;
  items: Item[];
  prefectures: Prefecture[];
  prices: PriceRecord[];
}
