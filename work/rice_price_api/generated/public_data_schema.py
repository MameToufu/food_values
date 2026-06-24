# Generated from schemas/rice-dashboard/public-data.schema.json. Do not edit by hand.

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


PUBLIC_DATA_SCHEMA: dict[str, object] = json.loads(r"""{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://example.local/schemas/rice-dashboard/public-data.schema.json",
  "title": "Rice Dashboard Public Data",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "manifest",
    "items",
    "prefectures",
    "representative_areas",
    "prices_annual"
  ],
  "properties": {
    "manifest": {
      "$ref": "#/$defs/Manifest"
    },
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Item"
      }
    },
    "prefectures": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Prefecture"
      }
    },
    "representative_areas": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/RepresentativeArea"
      }
    },
    "prices_annual": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/PriceRecord"
      }
    }
  },
  "$defs": {
    "Manifest": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "schema_version",
        "retrieved_at",
        "generated_at",
        "stats_data_id",
        "source_table_name",
        "source_url",
        "default_prefecture_code",
        "target_items",
        "year_range",
        "record_count",
        "files",
        "notes"
      ],
      "properties": {
        "schema_version": {
          "type": "string",
          "minLength": 1
        },
        "retrieved_at": {
          "type": "string",
          "minLength": 1
        },
        "generated_at": {
          "type": "string",
          "minLength": 1
        },
        "stats_data_id": {
          "type": "string",
          "minLength": 1
        },
        "source_table_name": {
          "type": "string",
          "minLength": 1
        },
        "source_url": {
          "type": "string",
          "pattern": "^https://www\\.e-stat\\.go\\.jp/.*"
        },
        "default_prefecture_code": {
          "anyOf": [
            {
              "type": "string",
              "pattern": "^[0-9]{2}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "target_items": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1
          }
        },
        "year_range": {
          "anyOf": [
            {
              "$ref": "#/$defs/YearRange"
            },
            {
              "type": "null"
            }
          ]
        },
        "record_count": {
          "type": "integer",
          "minimum": 0
        },
        "files": {
          "$ref": "#/$defs/ManifestFiles"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "ManifestFiles": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "manifest",
        "items",
        "prefectures",
        "prices_annual",
        "representative_areas"
      ],
      "properties": {
        "manifest": {
          "type": "string",
          "const": "/data/manifest.json"
        },
        "items": {
          "type": "string",
          "const": "/data/items.json"
        },
        "prefectures": {
          "type": "string",
          "const": "/data/prefectures.json"
        },
        "prices_annual": {
          "type": "string",
          "const": "/data/prices.annual.json"
        },
        "representative_areas": {
          "type": "string",
          "const": "/data/representative_areas.json"
        }
      }
    },
    "YearRange": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "start",
        "end"
      ],
      "properties": {
        "start": {
          "type": "integer"
        },
        "end": {
          "type": "integer"
        }
      }
    },
    "Item": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "item_code",
        "item_name",
        "validation_status",
        "is_primary_target",
        "include_in_dashboard",
        "note"
      ],
      "properties": {
        "item_code": {
          "type": "string",
          "minLength": 1
        },
        "item_name": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1
            },
            {
              "type": "null"
            }
          ]
        },
        "validation_status": {
          "type": "string",
          "enum": [
            "found",
            "missing"
          ]
        },
        "is_primary_target": {
          "type": "boolean"
        },
        "include_in_dashboard": {
          "type": "boolean"
        },
        "note": {
          "type": "string"
        }
      }
    },
    "Prefecture": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "prefecture_code",
        "prefecture_name",
        "capital_city",
        "current_representative_area_code"
      ],
      "properties": {
        "prefecture_code": {
          "type": "string",
          "pattern": "^[0-9]{2}$"
        },
        "prefecture_name": {
          "type": "string",
          "minLength": 1
        },
        "capital_city": {
          "type": "string",
          "minLength": 1
        },
        "current_representative_area_code": {
          "type": "string",
          "minLength": 1
        }
      }
    },
    "RepresentativeArea": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "prefecture_code",
        "prefecture_name",
        "area_code",
        "valid_from_year",
        "valid_to_year",
        "note"
      ],
      "properties": {
        "prefecture_code": {
          "type": "string",
          "pattern": "^[0-9]{2}$"
        },
        "prefecture_name": {
          "type": "string",
          "minLength": 1
        },
        "area_code": {
          "type": "string",
          "minLength": 1
        },
        "valid_from_year": {
          "type": "integer"
        },
        "valid_to_year": {
          "anyOf": [
            {
              "type": "integer"
            },
            {
              "type": "null"
            }
          ]
        },
        "note": {
          "type": "string"
        }
      }
    },
    "PriceRecord": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "source_stats_data_id",
        "source_table_name",
        "item_code",
        "item_name",
        "area_code",
        "area_name",
        "prefecture_code",
        "prefecture_name",
        "year",
        "period_type",
        "price_yen",
        "unit",
        "is_prefectural_capital"
      ],
      "properties": {
        "source_stats_data_id": {
          "type": "string",
          "minLength": 1
        },
        "source_table_name": {
          "type": "string",
          "minLength": 1
        },
        "item_code": {
          "type": "string",
          "minLength": 1
        },
        "item_name": {
          "type": "string",
          "minLength": 1
        },
        "area_code": {
          "type": "string",
          "minLength": 1
        },
        "area_name": {
          "type": "string",
          "minLength": 1
        },
        "prefecture_code": {
          "anyOf": [
            {
              "type": "string",
              "pattern": "^[0-9]{2}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "prefecture_name": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1
            },
            {
              "type": "null"
            }
          ]
        },
        "year": {
          "type": "integer"
        },
        "period_type": {
          "type": "string",
          "const": "annual_average"
        },
        "price_yen": {
          "anyOf": [
            {
              "type": "number"
            },
            {
              "type": "null"
            }
          ]
        },
        "unit": {
          "type": "string",
          "minLength": 1
        },
        "is_prefectural_capital": {
          "type": "boolean"
        }
      }
    }
  }
}""")
PUBLIC_DATA_SCHEMA_PATH = Path(__file__).resolve().parents[3] / "schemas" / "rice-dashboard" / "public-data.schema.json"
