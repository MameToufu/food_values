// Generated from schemas/rice-dashboard/public-data.schema.json. Do not edit by hand.

export type ValidationStatus = "found" | "missing";
export type PeriodType = "annual_average";

export interface ManifestFiles {
  manifest: "/data/manifest.json";
  items: "/data/items.json";
  prefectures: "/data/prefectures.json";
  prices_annual: "/data/prices.annual.json";
  representative_areas: "/data/representative_areas.json";
}

export interface YearRange {
  start: number;
  end: number;
}

export interface Manifest {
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
}

export interface Item {
  item_code: string;
  item_name: string | null;
  validation_status: ValidationStatus;
  is_primary_target: boolean;
  include_in_dashboard: boolean;
  note: string;
}

export interface Prefecture {
  prefecture_code: string;
  prefecture_name: string;
  capital_city: string;
  current_representative_area_code: string;
}

export interface RepresentativeArea {
  prefecture_code: string;
  prefecture_name: string;
  area_code: string;
  valid_from_year: number;
  valid_to_year: number | null;
  note: string;
}

export interface PriceRecord {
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
}

export interface PublicPayload {
  manifest: Manifest;
  items: Item[];
  prefectures: Prefecture[];
  representative_areas: RepresentativeArea[];
  prices_annual: PriceRecord[];
}

export const publicDataSchema = {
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
} as const;
