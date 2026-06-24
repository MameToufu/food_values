#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = PROJECT_ROOT / "schemas" / "rice-dashboard" / "public-data.schema.json"
TS_OUTPUT_PATH = PROJECT_ROOT / "apps" / "rice-dashboard" / "src" / "generated" / "public-data.ts"
PY_OUTPUT_PATH = PROJECT_ROOT / "work" / "rice_price_api" / "generated" / "public_data_schema.py"

HEADER = "Generated from schemas/rice-dashboard/public-data.schema.json. Do not edit by hand."


def load_schema() -> dict[str, object]:
    payload = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("public data schema root must be an object")
    return payload


def ts_source(schema: dict[str, object]) -> str:
    schema_json = json.dumps(schema, ensure_ascii=False, indent=2)
    return f"""// {HEADER}

export type ValidationStatus = "found" | "missing";
export type PeriodType = "annual_average";

export interface ManifestFiles {{
  manifest: "/data/manifest.json";
  items: "/data/items.json";
  prefectures: "/data/prefectures.json";
  prices_annual: "/data/prices.annual.json";
  representative_areas: "/data/representative_areas.json";
}}

export interface YearRange {{
  start: number;
  end: number;
}}

export interface Manifest {{
  schema_version: string;
  retrieved_at: string;
  generated_at: string;
  stats_data_id: string;
  source_table_name: string;
  source_url: string;
  default_prefecture_code: string | null;
  target_items: string[];
  year_range: YearRange | null;
  record_count: number;
  files: ManifestFiles;
  notes: string[];
}}

export interface Item {{
  item_code: string;
  item_name: string | null;
  validation_status: ValidationStatus;
  is_primary_target: boolean;
  include_in_dashboard: boolean;
  note: string;
}}

export interface Prefecture {{
  prefecture_code: string;
  prefecture_name: string;
  capital_city: string;
  current_representative_area_code: string;
}}

export interface RepresentativeArea {{
  prefecture_code: string;
  prefecture_name: string;
  area_code: string;
  valid_from_year: number;
  valid_to_year: number | null;
  note: string;
}}

export interface PriceRecord {{
  source_stats_data_id: string;
  source_table_name: string;
  item_code: string;
  item_name: string;
  area_code: string;
  area_name: string;
  prefecture_code: string | null;
  prefecture_name: string | null;
  year: number;
  period_type: PeriodType;
  price_yen: number | null;
  unit: string;
  is_prefectural_capital: boolean;
}}

export interface PublicPayload {{
  manifest: Manifest;
  items: Item[];
  prefectures: Prefecture[];
  representative_areas: RepresentativeArea[];
  prices_annual: PriceRecord[];
}}

export const publicDataSchema = {schema_json} as const;
"""


def py_source(schema: dict[str, object]) -> str:
    schema_json = json.dumps(schema, ensure_ascii=False, indent=2)
    return f'''# {HEADER}

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal, TypedDict


class ManifestFiles(TypedDict):
    manifest: Literal["/data/manifest.json"]
    items: Literal["/data/items.json"]
    prefectures: Literal["/data/prefectures.json"]
    prices_annual: Literal["/data/prices.annual.json"]
    representative_areas: Literal["/data/representative_areas.json"]


class YearRange(TypedDict):
    start: int
    end: int


class PublicManifest(TypedDict):
    schema_version: str
    retrieved_at: str
    generated_at: str
    stats_data_id: str
    source_table_name: str
    source_url: str
    default_prefecture_code: str | None
    target_items: list[str]
    year_range: YearRange | None
    record_count: int
    files: ManifestFiles
    notes: list[str]


class PublicItem(TypedDict):
    item_code: str
    item_name: str | None
    validation_status: Literal["found", "missing"]
    is_primary_target: bool
    include_in_dashboard: bool
    note: str


class PublicPrefecture(TypedDict):
    prefecture_code: str
    prefecture_name: str
    capital_city: str
    current_representative_area_code: str


class PublicRepresentativeArea(TypedDict):
    prefecture_code: str
    prefecture_name: str
    area_code: str
    valid_from_year: int
    valid_to_year: int | None
    note: str


class AnnualPriceRow(TypedDict):
    source_stats_data_id: str
    source_table_name: str
    item_code: str
    item_name: str
    area_code: str
    area_name: str
    prefecture_code: str | None
    prefecture_name: str | None
    year: int
    period_type: Literal["annual_average"]
    price_yen: int | float | None
    unit: str
    is_prefectural_capital: bool


class PublicPayload(TypedDict):
    manifest: PublicManifest
    items: list[PublicItem]
    prefectures: list[PublicPrefecture]
    representative_areas: list[PublicRepresentativeArea]
    prices_annual: list[AnnualPriceRow]


PUBLIC_DATA_SCHEMA: dict[str, object] = json.loads(r"""{schema_json}""")
PUBLIC_DATA_SCHEMA_PATH = Path(__file__).resolve().parents[3] / "schemas" / "rice-dashboard" / "public-data.schema.json"
'''


def write_if_changed(path: Path, content: str, *, check: bool) -> bool:
    current = path.read_text(encoding="utf-8") if path.exists() else None
    if current == content:
        return True
    if check:
        sys.stderr.write(f"生成物が最新ではありません: {path.relative_to(PROJECT_ROOT)}\n")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate public JSON types from JSON Schema.")
    parser.add_argument("--check", action="store_true", help="Fail if generated files are not up to date.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    schema = load_schema()
    ok = True
    ok &= write_if_changed(TS_OUTPUT_PATH, ts_source(schema), check=args.check)
    ok &= write_if_changed(PY_OUTPUT_PATH, py_source(schema), check=args.check)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
