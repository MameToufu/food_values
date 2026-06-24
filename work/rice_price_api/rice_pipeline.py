from __future__ import annotations

import gzip
import json
import math
import re
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict, cast

from work.rice_price_api.generated.public_data_schema import (
    PUBLIC_DATA_SCHEMA,
    AnnualPriceRow,
    ManifestFiles,
    PublicItem,
    PublicManifest,
    PublicPayload,
    PublicPrefecture,
    PublicRepresentativeArea,
)
from work.rice_price_api.generated.public_data_schema import (
    PUBLIC_DATA_SCHEMA_PATH as GENERATED_PUBLIC_DATA_SCHEMA_PATH,
)

type JsonValue = str | int | float | bool | None | list[JsonValue] | dict[str, JsonValue]
type JsonObject = dict[str, JsonValue]


class Prefecture(TypedDict):
    prefecture_code: str
    prefecture_name: str
    capital_city: str
    representative_area_code: str


class RepresentativeAreaHistoryRow(TypedDict):
    prefecture_code: str
    area_code: str
    valid_from_year: int
    valid_to_year: int | None
    note: str


class ItemValidation(TypedDict):
    item_code: str
    item_name: str | None
    status: Literal["found", "missing"]
    validation_status: Literal["found", "missing"]
    dimension_id: str | None
    dimension_name: str | None
    filter_param: str | None
    is_primary_target: bool
    include_in_dashboard: bool
    note: str


class PipelineConfig(TypedDict):
    stats_data_id: str
    target_item_codes: list[str]
    primary_item_codes: list[str]
    dashboard_item_name_keywords: list[str]
    raw_dir: str
    public_dir: str
    source_url: str
    api_limit: int
    min_year: int
    default_prefecture_code: str | None


MODULE_DIR = Path(__file__).resolve().parent
DEFAULT_PIPELINE_CONFIG_PATH = MODULE_DIR / "config.example.json"
PREFECTURES_PATH = MODULE_DIR / "master_data" / "prefectures.json"
REPRESENTATIVE_AREA_HISTORY_PATH = MODULE_DIR / "master_data" / "representative_area_history.json"
PUBLIC_DATA_SCHEMA_PATH = GENERATED_PUBLIC_DATA_SCHEMA_PATH


def read_json(path: Path) -> JsonValue:
    return cast(JsonValue, json.loads(path.read_text(encoding="utf-8")))


def require_object(value: JsonValue, source: str) -> JsonObject:
    if not isinstance(value, dict):
        raise ValueError(f"{source} must be a JSON object.")
    return value


def require_object_list(value: JsonValue, source: str) -> list[JsonObject]:
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError(f"{source} must be a JSON object array.")
    return cast(list[JsonObject], value)


def require_str(value: JsonValue, key: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} must be a non-empty string.")
    return value


def require_optional_str(value: JsonValue, key: str) -> str | None:
    if value is None:
        return None
    return require_str(value, key)


def require_int(value: JsonValue, key: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{key} must be an integer.")
    return value


def require_str_list(value: JsonValue, key: str) -> list[str]:
    if not isinstance(value, list) or not value or not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{key} must be a non-empty string array.")
    return cast(list[str], value)


def load_pipeline_config(path: Path = DEFAULT_PIPELINE_CONFIG_PATH) -> PipelineConfig:
    config = require_object(read_json(path), str(path))
    loaded: PipelineConfig = {
        "stats_data_id": require_str(config.get("stats_data_id"), "stats_data_id"),
        "target_item_codes": require_str_list(config.get("target_item_codes"), "target_item_codes"),
        "primary_item_codes": require_str_list(config.get("primary_item_codes"), "primary_item_codes"),
        "dashboard_item_name_keywords": require_str_list(
            config.get("dashboard_item_name_keywords"), "dashboard_item_name_keywords"
        ),
        "raw_dir": require_str(config.get("raw_dir"), "raw_dir"),
        "public_dir": require_str(config.get("public_dir"), "public_dir"),
        "source_url": require_str(config.get("source_url"), "source_url"),
        "api_limit": require_int(config.get("api_limit"), "api_limit"),
        "min_year": require_int(config.get("min_year"), "min_year"),
        "default_prefecture_code": require_optional_str(
            config.get("default_prefecture_code"), "default_prefecture_code"
        ),
    }
    validate_pipeline_config(loaded)
    return loaded


def validate_pipeline_config(config: PipelineConfig) -> None:
    errors: list[str] = []
    if not config["stats_data_id"].strip():
        errors.append("stats_data_id must be a non-empty string.")
    if not config["target_item_codes"]:
        errors.append("target_item_codes must not be empty.")
    if config["api_limit"] <= 0:
        errors.append("api_limit must be a positive integer.")
    if not 1900 <= config["min_year"] <= 2100:
        errors.append("min_year must be between 1900 and 2100.")
    default_prefecture_code = config["default_prefecture_code"]
    if default_prefecture_code is not None:
        if not (len(default_prefecture_code) == 2 and default_prefecture_code.isdigit()):
            errors.append("default_prefecture_code must be a two-digit prefecture code.")
        elif default_prefecture_code not in {f"{number:02d}" for number in range(1, 48)}:
            errors.append("default_prefecture_code must be between 01 and 47.")
    if not config["raw_dir"].strip():
        errors.append("raw_dir must be a non-empty string.")
    if not config["public_dir"].strip():
        errors.append("public_dir must be a non-empty string.")
    if errors:
        raise ValueError("; ".join(errors))


@lru_cache(maxsize=1)
def default_pipeline_config() -> PipelineConfig:
    return load_pipeline_config(DEFAULT_PIPELINE_CONFIG_PATH)


DEFAULT_STATS_DATA_ID = "0003420453"
DEFAULT_SOURCE_URL = "https://www.e-stat.go.jp/dbview?sid=0003420453"


def parse_prefecture(row: JsonObject) -> Prefecture:
    return {
        "prefecture_code": require_str(row.get("prefecture_code"), "prefecture_code"),
        "prefecture_name": require_str(row.get("prefecture_name"), "prefecture_name"),
        "capital_city": require_str(row.get("capital_city"), "capital_city"),
        "representative_area_code": require_str(row.get("representative_area_code"), "representative_area_code"),
    }


def parse_representative_area_history_row(row: JsonObject) -> RepresentativeAreaHistoryRow:
    return {
        "prefecture_code": require_str(row.get("prefecture_code"), "prefecture_code"),
        "area_code": require_str(row.get("area_code"), "area_code"),
        "valid_from_year": require_int(row.get("valid_from_year"), "valid_from_year"),
        "valid_to_year": require_int(row.get("valid_to_year"), "valid_to_year")
        if row.get("valid_to_year") is not None
        else None,
        "note": require_str(row.get("note"), "note"),
    }


def load_prefectures(path: Path = PREFECTURES_PATH) -> list[Prefecture]:
    return [parse_prefecture(row) for row in require_object_list(read_json(path), str(path))]


def load_special_representative_area_history(
    path: Path = REPRESENTATIVE_AREA_HISTORY_PATH,
) -> list[RepresentativeAreaHistoryRow]:
    return [parse_representative_area_history_row(row) for row in require_object_list(read_json(path), str(path))]


def build_representative_area_history(
    prefectures: list[Prefecture],
    special_history: list[RepresentativeAreaHistoryRow],
) -> list[RepresentativeAreaHistoryRow]:
    special_prefecture_codes = {row["prefecture_code"] for row in special_history}
    history: list[RepresentativeAreaHistoryRow] = [
        {
            "prefecture_code": pref["prefecture_code"],
            "area_code": pref["representative_area_code"],
            "valid_from_year": 2000,
            "valid_to_year": None,
            "note": pref["capital_city"],
        }
        for pref in prefectures
        if pref["prefecture_code"] not in special_prefecture_codes
    ]
    history.extend(special_history)
    history.sort(key=lambda row: (row["prefecture_code"], row["valid_from_year"], row["area_code"]))
    return history


def validate_master_data(
    prefectures: list[Prefecture],
    representative_area_history: list[RepresentativeAreaHistoryRow],
) -> list[str]:
    errors: list[str] = []
    prefecture_codes = [pref["prefecture_code"] for pref in prefectures]
    if len(prefectures) != 47:
        errors.append(f"prefectures must contain 47 rows, got {len(prefectures)}")
    if len(prefecture_codes) != len(set(prefecture_codes)):
        errors.append("prefecture_code must be unique")

    prefecture_by_code = {pref["prefecture_code"]: pref for pref in prefectures}
    history_by_prefecture: dict[str, list[RepresentativeAreaHistoryRow]] = {}
    for row in representative_area_history:
        pref_code = row["prefecture_code"]
        if pref_code not in prefecture_by_code:
            errors.append(f"representative area history has unknown prefecture_code: {pref_code}")
        valid_to = row["valid_to_year"]
        if valid_to is not None and valid_to < row["valid_from_year"]:
            errors.append(f"representative area history has invalid year range: {pref_code} {row['area_code']}")
        history_by_prefecture.setdefault(pref_code, []).append(row)

    for pref_code, rows in history_by_prefecture.items():
        ordered = sorted(rows, key=lambda row: row["valid_from_year"])
        current_rows = [row for row in ordered if row["valid_to_year"] is None]
        if len(current_rows) != 1:
            errors.append(f"{pref_code} must have exactly one current representative area")
        elif pref_code in prefecture_by_code:
            expected_area = prefecture_by_code[pref_code]["representative_area_code"]
            if current_rows[0]["area_code"] != expected_area:
                errors.append(f"{pref_code} current representative area must be {expected_area}")

        previous_to: int | None = None
        for row in ordered:
            if previous_to is not None and row["valid_from_year"] <= previous_to:
                errors.append(f"{pref_code} representative area history has overlapping year ranges")
            previous_to = row["valid_to_year"]

    errors.extend(
        f"{pref_code} has no representative area history"
        for pref_code in prefecture_codes
        if pref_code not in history_by_prefecture
    )

    return errors


def load_master_data() -> tuple[list[Prefecture], list[RepresentativeAreaHistoryRow]]:
    prefectures = load_prefectures()
    representative_area_history = build_representative_area_history(
        prefectures,
        load_special_representative_area_history(),
    )
    errors = validate_master_data(prefectures, representative_area_history)
    if errors:
        raise ValueError("Invalid master data: " + "; ".join(errors))
    return prefectures, representative_area_history


@lru_cache(maxsize=1)
def default_master_data() -> tuple[list[Prefecture], list[RepresentativeAreaHistoryRow]]:
    return load_master_data()


def public_prefectures(prefectures: list[Prefecture] | None = None) -> list[PublicPrefecture]:
    prefectures = prefectures or default_master_data()[0]
    return [
        {
            "prefecture_code": pref["prefecture_code"],
            "prefecture_name": pref["prefecture_name"],
            "capital_city": pref["capital_city"],
            "current_representative_area_code": pref["representative_area_code"],
        }
        for pref in prefectures
    ]


def public_representative_areas(
    prefectures: list[Prefecture] | None = None,
    representative_area_history: list[RepresentativeAreaHistoryRow] | None = None,
) -> list[PublicRepresentativeArea]:
    if prefectures is None or representative_area_history is None:
        prefectures, representative_area_history = default_master_data()
    prefecture_by_code = {pref["prefecture_code"]: pref for pref in prefectures}
    rows: list[PublicRepresentativeArea] = []
    for row in representative_area_history:
        pref = prefecture_by_code[row["prefecture_code"]]
        rows.append(
            {
                "prefecture_code": row["prefecture_code"],
                "prefecture_name": pref["prefecture_name"],
                "area_code": row["area_code"],
                "valid_from_year": row["valid_from_year"],
                "valid_to_year": row["valid_to_year"],
                "note": row["note"],
            }
        )
    return rows


def prefecture_for_area_year(
    area_code: str,
    year: int,
    prefectures: list[Prefecture] | None = None,
    representative_area_history: list[RepresentativeAreaHistoryRow] | None = None,
) -> Prefecture | None:
    if prefectures is None or representative_area_history is None:
        prefectures, representative_area_history = default_master_data()
    prefecture_by_code = {pref["prefecture_code"]: pref for pref in prefectures}
    for row in representative_area_history:
        if row["area_code"] != area_code:
            continue
        valid_to = row["valid_to_year"]
        if row["valid_from_year"] <= year and (valid_to is None or year <= valid_to):
            return prefecture_by_code[row["prefecture_code"]]
    return None


def now_utc_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_list(value: JsonValue) -> list[JsonValue]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def as_object(value: JsonValue) -> JsonObject:
    return value if isinstance(value, dict) else {}


def object_value(mapping: JsonObject, key: str) -> JsonObject:
    return as_object(mapping.get(key))


def object_list(value: JsonValue) -> list[JsonObject]:
    return [item for item in ensure_list(value) if isinstance(item, dict)]


def class_objects(meta: JsonObject) -> list[JsonObject]:
    class_inf = object_value(object_value(object_value(meta, "GET_META_INFO"), "METADATA_INF"), "CLASS_INF")
    return object_list(class_inf.get("CLASS_OBJ"))


def classes_for_dimension(meta: JsonObject, dimension_id: str) -> list[JsonObject]:
    for obj in class_objects(meta):
        if obj.get("@id") == dimension_id:
            return object_list(obj.get("CLASS"))
    return []


def get_code_name(meta: JsonObject, dimension_id: str, code: str) -> str:
    for cls in classes_for_dimension(meta, dimension_id):
        if str(cls.get("@code")) == str(code):
            return str(cls.get("@name", code))
    return str(code)


def filter_param_for_dimension(dimension_id: str) -> str:
    if dimension_id == "tab":
        return "cdTab"
    if dimension_id == "area":
        return "cdArea"
    if dimension_id == "time":
        return "cdTime"
    if dimension_id.startswith("cat") and len(dimension_id) == 5:
        return f"cdCat{dimension_id[-2:]}"
    return f"cd{dimension_id[:1].upper()}{dimension_id[1:]}"


def table_name(meta: JsonObject) -> str:
    table = object_value(object_value(object_value(meta, "GET_META_INFO"), "METADATA_INF"), "TABLE_INF")
    title = table.get("TITLE")
    if isinstance(title, dict):
        return str(title.get("$") or title.get("@name") or table.get("STAT_NAME") or "")
    if title:
        return str(title)
    return str(table.get("STAT_NAME") or "小売物価統計調査")


def stats_data_id(meta: JsonObject) -> str:
    table = object_value(object_value(object_value(meta, "GET_META_INFO"), "METADATA_INF"), "TABLE_INF")
    return str(table.get("@id") or DEFAULT_STATS_DATA_ID)


def find_item_candidates(
    meta: JsonObject,
    item_codes: list[str],
    *,
    primary_item_codes: list[str] | None = None,
    dashboard_item_name_keywords: list[str] | None = None,
) -> dict[str, ItemValidation]:
    config = default_pipeline_config()
    primary_item_code_set = set(primary_item_codes or config["primary_item_codes"])
    dashboard_keywords = dashboard_item_name_keywords or config["dashboard_item_name_keywords"]
    result: dict[str, ItemValidation] = {}
    for item_code in item_codes:
        match: tuple[JsonObject, JsonObject] | None = None
        for obj in class_objects(meta):
            for cls in object_list(obj.get("CLASS")):
                if str(cls.get("@code")) == str(item_code):
                    match = (obj, cls)
                    break
            if match:
                break

        if not match:
            result[item_code] = {
                "item_code": item_code,
                "item_name": None,
                "status": "missing",
                "validation_status": "missing",
                "dimension_id": None,
                "dimension_name": None,
                "filter_param": None,
                "is_primary_target": item_code in primary_item_code_set,
                "include_in_dashboard": False,
                "note": "対象表のメタ情報に品目コードが見つかりません。",
            }
            continue

        obj, cls = match
        item_name = str(cls.get("@name", item_code))
        dimension_id = str(obj.get("@id") or "")
        include = any(keyword in item_name for keyword in dashboard_keywords)
        result[item_code] = {
            "item_code": item_code,
            "item_name": item_name,
            "status": "found",
            "validation_status": "found",
            "dimension_id": dimension_id,
            "dimension_name": str(obj.get("@name", "")),
            "filter_param": filter_param_for_dimension(dimension_id),
            "is_primary_target": item_code in primary_item_code_set,
            "include_in_dashboard": include,
            "note": "米関連品目として表示対象に含めます。"
            if include
            else "取得可能ですが、米関連品目ではないため既定表示から除外します。",
        }
    return result


def extract_values(stats_pages: list[JsonObject]) -> list[JsonObject]:
    values: list[JsonObject] = []
    for page in stats_pages:
        data_inf = object_value(object_value(object_value(page, "GET_STATS_DATA"), "STATISTICAL_DATA"), "DATA_INF")
        values.extend(object_list(data_inf.get("VALUE")))
    return values


def parse_price(value: JsonValue) -> int | float | None:
    if value is None:
        return None
    text = str(value).replace(",", "").strip()
    if not text or text in {"-", "…", "...", "X"}:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    return int(number) if number.is_integer() else number


def parse_year(time_code: str, time_name: str) -> int | None:
    for source in (time_name, time_code):
        digits = "".join(ch for ch in str(source) if ch.isdigit())
        if len(digits) >= 4:
            year = int(digits[:4])
            if 1900 <= year <= 2100:
                return year
    return None


def item_dimension_from_value(value: JsonObject) -> str:
    cat_dimensions = sorted(
        (key[1:] for key in value if key.startswith("@cat") and value.get(key)),
        reverse=True,
    )
    if cat_dimensions:
        return cat_dimensions[0]
    return "tab"


def normalize_stat_values(meta: JsonObject, stats_pages: list[JsonObject]) -> list[AnnualPriceRow]:
    rows: list[AnnualPriceRow] = []
    for value in extract_values(stats_pages):
        item_dimension = item_dimension_from_value(value)
        item_code = value.get(f"@{item_dimension}") if item_dimension != "tab" else value.get("@tab")
        area_code = str(value.get("@area", ""))
        time_code = str(value.get("@time", ""))
        time_name = get_code_name(meta, "time", time_code)
        year = parse_year(time_code, time_name)
        price = parse_price(value.get("$") or value.get("@value"))

        if not item_code or not area_code or year is None:
            continue

        pref = prefecture_for_area_year(area_code, year)
        rows.append(
            {
                "source_stats_data_id": stats_data_id(meta),
                "source_table_name": table_name(meta),
                "item_code": str(item_code),
                "item_name": get_code_name(meta, item_dimension, str(item_code)),
                "area_code": area_code,
                "area_name": get_code_name(meta, "area", area_code),
                "prefecture_code": pref["prefecture_code"] if pref else None,
                "prefecture_name": pref["prefecture_name"] if pref else None,
                "year": year,
                "period_type": "annual_average",
                "price_yen": price,
                "unit": str(value.get("@unit") or "円"),
                "is_prefectural_capital": pref is not None,
            }
        )
    rows.sort(key=lambda row: (row["item_code"], row["year"], row["area_code"]))
    return rows


def build_public_payload(
    meta: JsonObject,
    item_validation: dict[str, ItemValidation],
    rows: list[AnnualPriceRow],
    retrieved_at: str,
    source_url: str = DEFAULT_SOURCE_URL,
    default_prefecture_code: str | None = None,
    min_year: int | None = None,
) -> PublicPayload:
    if min_year is not None:
        rows = [row for row in rows if row["year"] >= min_year]
    years = sorted({row["year"] for row in rows})
    items: list[PublicItem] = [
        {
            "item_code": item["item_code"],
            "item_name": item["item_name"],
            "validation_status": item["validation_status"],
            "is_primary_target": item["is_primary_target"],
            "include_in_dashboard": item["include_in_dashboard"],
            "note": item["note"],
        }
        for item in item_validation.values()
    ]
    files: ManifestFiles = {
        "manifest": "/data/manifest.json",
        "items": "/data/items.json",
        "prefectures": "/data/prefectures.json",
        "prices_annual": "/data/prices.annual.json",
        "representative_areas": "/data/representative_areas.json",
    }
    manifest: PublicManifest = {
        "schema_version": "1.0.0",
        "retrieved_at": retrieved_at,
        "generated_at": now_utc_iso(),
        "stats_data_id": stats_data_id(meta),
        "source_table_name": table_name(meta),
        "source_url": source_url,
        "default_prefecture_code": default_prefecture_code,
        "target_items": [item["item_code"] for item in items],
        "year_range": {"start": min(years), "end": max(years)} if years else None,
        "record_count": len(rows),
        "files": files,
        "notes": [
            "都道府県代表値は、年次ごとの代表地点履歴に基づく県庁所在地の小売価格です。",
            "e-Stat APIキーは公開JSONには含めていません。",
        ],
    }
    return {
        "manifest": manifest,
        "items": items,
        "prefectures": public_prefectures(),
        "representative_areas": public_representative_areas(),
        "prices_annual": rows,
    }


def schema_path(parts: list[str]) -> str:
    return ".".join(parts) if parts else "$"


def resolve_schema_ref(schema: JsonObject, ref: str) -> JsonObject:
    if not ref.startswith("#/"):
        raise ValueError(f"Unsupported JSON Schema ref: {ref}")
    current: object = schema
    for part in ref.removeprefix("#/").split("/"):
        if not isinstance(current, dict):
            raise ValueError(f"Invalid JSON Schema ref: {ref}")
        current = current[part]
    if not isinstance(current, dict):
        raise ValueError(f"JSON Schema ref does not point to an object: {ref}")
    return cast(JsonObject, current)


def json_type_matches(value: object, expected_type: str) -> bool:
    if expected_type == "null":
        return value is None
    if expected_type == "boolean":
        return isinstance(value, bool)
    if expected_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected_type == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    if expected_type == "string":
        return isinstance(value, str)
    if expected_type == "array":
        return isinstance(value, list)
    if expected_type == "object":
        return isinstance(value, dict)
    raise ValueError(f"Unsupported JSON Schema type: {expected_type}")


def validate_json_schema_value(
    value: object,
    schema_node: JsonObject,
    root_schema: JsonObject,
    path_parts: list[str] | None = None,
) -> list[str]:
    path_parts = path_parts or []
    errors: list[str] = []

    ref = schema_node.get("$ref")
    if isinstance(ref, str):
        return validate_json_schema_value(value, resolve_schema_ref(root_schema, ref), root_schema, path_parts)

    any_of = schema_node.get("anyOf")
    if isinstance(any_of, list):
        collected_errors: list[str] = []
        for option in any_of:
            if not isinstance(option, dict):
                continue
            option_errors = validate_json_schema_value(value, cast(JsonObject, option), root_schema, path_parts)
            if not option_errors:
                return []
            collected_errors.extend(option_errors)
        return collected_errors or [f"{schema_path(path_parts)} does not match any allowed schema"]

    expected_type = schema_node.get("type")
    if isinstance(expected_type, str) and not json_type_matches(value, expected_type):
        return [f"{schema_path(path_parts)} must be {expected_type}"]

    if "const" in schema_node and value != schema_node["const"]:
        errors.append(f"{schema_path(path_parts)} must be {schema_node['const']!r}")

    enum_values = schema_node.get("enum")
    if isinstance(enum_values, list) and value not in enum_values:
        errors.append(f"{schema_path(path_parts)} must be one of {enum_values!r}")

    if isinstance(value, str):
        min_length = schema_node.get("minLength")
        if isinstance(min_length, int) and len(value) < min_length:
            errors.append(f"{schema_path(path_parts)} must have length >= {min_length}")
        pattern = schema_node.get("pattern")
        if isinstance(pattern, str) and re.fullmatch(pattern, value) is None:
            errors.append(f"{schema_path(path_parts)} must match {pattern!r}")

    if isinstance(value, int | float) and not isinstance(value, bool):
        minimum = schema_node.get("minimum")
        if isinstance(minimum, int | float) and value < minimum:
            errors.append(f"{schema_path(path_parts)} must be >= {minimum}")

    if isinstance(value, list):
        item_schema = schema_node.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                errors.extend(
                    validate_json_schema_value(
                        item,
                        cast(JsonObject, item_schema),
                        root_schema,
                        [*path_parts, str(index)],
                    )
                )

    if isinstance(value, dict):
        properties = schema_node.get("properties")
        object_properties = cast(dict[str, JsonObject], properties) if isinstance(properties, dict) else {}
        required = schema_node.get("required")
        if isinstance(required, list):
            errors.extend(
                f"{schema_path([*path_parts, key])} is required"
                for key in required
                if isinstance(key, str) and key not in value
            )
        if schema_node.get("additionalProperties") is False:
            errors.extend(
                f"{schema_path([*path_parts, str(key)])} is not allowed"
                for key in value
                if key not in object_properties
            )
        for key, property_schema in object_properties.items():
            if key in value:
                errors.extend(validate_json_schema_value(value[key], property_schema, root_schema, [*path_parts, key]))

    return errors


def validate_public_payload_schema(payload: object) -> list[str]:
    schema = cast(JsonObject, PUBLIC_DATA_SCHEMA)
    return validate_json_schema_value(payload, schema, schema)


def validate_public_payload(payload: PublicPayload) -> list[str]:
    errors = validate_public_payload_schema(payload)
    manifest = payload["manifest"]
    prices = payload["prices_annual"]
    items = payload["items"]
    prefectures = payload["prefectures"]
    expected_files = {
        "manifest": "/data/manifest.json",
        "items": "/data/items.json",
        "prefectures": "/data/prefectures.json",
        "prices_annual": "/data/prices.annual.json",
        "representative_areas": "/data/representative_areas.json",
    }

    if manifest["record_count"] != len(prices):
        errors.append(f"manifest.record_count is {manifest['record_count']}, expected {len(prices)}")

    years = [row["year"] for row in prices]
    expected_year_range = {"start": min(years), "end": max(years)} if years else None
    if manifest["year_range"] != expected_year_range:
        errors.append(f"manifest.year_range is {manifest['year_range']}, expected {expected_year_range}")

    item_codes = {item["item_code"] for item in items}
    if set(manifest["target_items"]) != item_codes:
        errors.append("manifest.target_items must match items.item_code values")

    for key, expected in expected_files.items():
        actual = manifest["files"].get(key)
        if actual != expected:
            errors.append(f"manifest.files.{key} is {actual!r}, expected {expected!r}")

    prefecture_codes = {pref["prefecture_code"] for pref in prefectures}
    if len(prefecture_codes) != 47:
        errors.append(f"prefectures must contain 47 unique prefecture_code values, got {len(prefecture_codes)}")

    seen = set()
    seen_prefectural_capitals = set()
    year_range = manifest["year_range"]
    for row in payload["prices_annual"]:
        key = (row["year"], row["area_code"], row["item_code"])
        if key in seen:
            errors.append(f"duplicate price row: {key}")
        seen.add(key)
        prefectural_key = (row["year"], row["item_code"], row["prefecture_code"])
        if row["is_prefectural_capital"]:
            if prefectural_key in seen_prefectural_capitals:
                errors.append(f"duplicate prefectural-capital row: {prefectural_key}")
            seen_prefectural_capitals.add(prefectural_key)
        price = row["price_yen"]
        if price is not None and (
            not isinstance(price, (int, float)) or isinstance(price, bool) or not math.isfinite(price)
        ):
            errors.append(f"price_yen is not numeric: {key}")
        if isinstance(price, (int, float)) and not isinstance(price, bool) and not math.isfinite(price):
            errors.append(f"price_yen is not finite: {key}")
        if not row["unit"]:
            errors.append(f"unit is empty: {key}")
        if year_range is not None and not year_range["start"] <= row["year"] <= year_range["end"]:
            errors.append(f"year is outside manifest.year_range: {key}")
        if row["source_stats_data_id"] != manifest["stats_data_id"]:
            errors.append(f"source_stats_data_id does not match manifest.stats_data_id: {key}")
        prefecture_code = row["prefecture_code"]
        if prefecture_code is not None and prefecture_code not in prefecture_codes:
            errors.append(f"unknown prefecture_code: {prefecture_code}")

    included_items = {item["item_code"] for item in payload["items"] if item["include_in_dashboard"]}
    for item_code in sorted(included_items):
        item_rows = [row for row in payload["prices_annual"] if row["item_code"] == item_code]
        if not item_rows:
            errors.append(f"include_in_dashboard item has no prices_annual rows: {item_code}")
            continue
        years = {row["year"] for row in payload["prices_annual"] if row["item_code"] == item_code}
        for year in years:
            capitals = [
                row
                for row in payload["prices_annual"]
                if row["item_code"] == item_code and row["year"] == year and row["is_prefectural_capital"]
            ]
            if len(capitals) != 47:
                errors.append(f"{item_code} {year} has {len(capitals)} prefectural-capital rows, expected 47")
    return errors


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_public_json(output_dir: Path, payload: PublicPayload, write_gzip: bool = True) -> dict[str, int]:
    files: dict[str, object] = {
        "manifest.json": payload["manifest"],
        "items.json": payload["items"],
        "prefectures.json": payload["prefectures"],
        "representative_areas.json": payload["representative_areas"],
        "prices.annual.json": payload["prices_annual"],
    }
    sizes: dict[str, int] = {}
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, content in files.items():
        path = output_dir / filename
        text = json.dumps(content, ensure_ascii=False, separators=(",", ":")) + "\n"
        path.write_text(text, encoding="utf-8")
        sizes[filename] = path.stat().st_size
        if write_gzip:
            gz_path = output_dir / f"{filename}.gz"
            with gzip.open(gz_path, "wt", encoding="utf-8") as fp:
                fp.write(text)
            sizes[f"{filename}.gz"] = gz_path.stat().st_size
    return sizes
