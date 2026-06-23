from __future__ import annotations

import gzip
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, TypedDict, cast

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


class PublicItem(TypedDict):
    item_code: str
    item_name: str | None
    validation_status: Literal["found", "missing"]
    is_primary_target: bool
    include_in_dashboard: bool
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


class YearRange(TypedDict):
    start: int
    end: int


class ManifestFiles(TypedDict):
    manifest: str
    items: str
    prefectures: str
    prices_annual: str
    representative_areas: str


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


class PublicPayload(TypedDict):
    manifest: PublicManifest
    items: list[PublicItem]
    prefectures: list[PublicPrefecture]
    representative_areas: list[PublicRepresentativeArea]
    prices_annual: list[AnnualPriceRow]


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
    if not isinstance(value, int):
        raise ValueError(f"{key} must be an integer.")
    return value


def require_str_list(value: JsonValue, key: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{key} must be a non-empty string array.")
    return cast(list[str], value)


def load_pipeline_config(path: Path = DEFAULT_PIPELINE_CONFIG_PATH) -> PipelineConfig:
    config = require_object(read_json(path), str(path))
    return {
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


DEFAULT_PIPELINE_CONFIG = load_pipeline_config()
STATS_DATA_ID = DEFAULT_PIPELINE_CONFIG["stats_data_id"]
SOURCE_URL = DEFAULT_PIPELINE_CONFIG["source_url"]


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


PREFECTURES, REPRESENTATIVE_AREA_HISTORY = load_master_data()
PREFECTURE_BY_CODE: dict[str, Prefecture] = {p["prefecture_code"]: p for p in PREFECTURES}


def public_prefectures() -> list[PublicPrefecture]:
    return [
        {
            "prefecture_code": pref["prefecture_code"],
            "prefecture_name": pref["prefecture_name"],
            "capital_city": pref["capital_city"],
            "current_representative_area_code": pref["representative_area_code"],
        }
        for pref in PREFECTURES
    ]


def public_representative_areas() -> list[PublicRepresentativeArea]:
    rows: list[PublicRepresentativeArea] = []
    for row in REPRESENTATIVE_AREA_HISTORY:
        pref = PREFECTURE_BY_CODE[row["prefecture_code"]]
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


def prefecture_for_area_year(area_code: str, year: int) -> Prefecture | None:
    for row in REPRESENTATIVE_AREA_HISTORY:
        if row["area_code"] != area_code:
            continue
        valid_to = row["valid_to_year"]
        if row["valid_from_year"] <= year and (valid_to is None or year <= valid_to):
            return PREFECTURE_BY_CODE[row["prefecture_code"]]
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
    return str(table.get("@id") or STATS_DATA_ID)


def find_item_candidates(
    meta: JsonObject,
    item_codes: list[str],
    *,
    primary_item_codes: list[str] | None = None,
    dashboard_item_name_keywords: list[str] | None = None,
) -> dict[str, ItemValidation]:
    config = DEFAULT_PIPELINE_CONFIG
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
    source_url: str = SOURCE_URL,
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


def validate_public_payload(payload: PublicPayload) -> list[str]:
    errors: list[str] = []
    seen = set()
    for row in payload["prices_annual"]:
        key = (row["year"], row["area_code"], row["item_code"])
        if key in seen:
            errors.append(f"duplicate price row: {key}")
        seen.add(key)
        if row["price_yen"] is not None and not isinstance(row["price_yen"], (int, float)):
            errors.append(f"price_yen is not numeric: {key}")

    included_items = {item["item_code"] for item in payload["items"] if item["include_in_dashboard"]}
    for item_code in sorted(included_items):
        years = {row["year"] for row in payload["prices_annual"] if row["item_code"] == item_code}
        for year in years:
            capitals = [
                row
                for row in payload["prices_annual"]
                if row["item_code"] == item_code and row["year"] == year and row["is_prefectural_capital"]
            ]
            if len(capitals) not in {0, 47}:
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
