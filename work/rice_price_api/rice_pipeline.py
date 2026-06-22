from __future__ import annotations

import gzip
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, TypedDict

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


STATS_DATA_ID = "0003420453"
SOURCE_URL = "https://www.e-stat.go.jp/dbview?sid=0003420453"

PREFECTURES: list[Prefecture] = [
    {
        "prefecture_code": "01",
        "prefecture_name": "北海道",
        "capital_city": "札幌市",
        "representative_area_code": "01100",
    },
    {
        "prefecture_code": "02",
        "prefecture_name": "青森県",
        "capital_city": "青森市",
        "representative_area_code": "02201",
    },
    {
        "prefecture_code": "03",
        "prefecture_name": "岩手県",
        "capital_city": "盛岡市",
        "representative_area_code": "03201",
    },
    {
        "prefecture_code": "04",
        "prefecture_name": "宮城県",
        "capital_city": "仙台市",
        "representative_area_code": "04100",
    },
    {
        "prefecture_code": "05",
        "prefecture_name": "秋田県",
        "capital_city": "秋田市",
        "representative_area_code": "05201",
    },
    {
        "prefecture_code": "06",
        "prefecture_name": "山形県",
        "capital_city": "山形市",
        "representative_area_code": "06201",
    },
    {
        "prefecture_code": "07",
        "prefecture_name": "福島県",
        "capital_city": "福島市",
        "representative_area_code": "07201",
    },
    {
        "prefecture_code": "08",
        "prefecture_name": "茨城県",
        "capital_city": "水戸市",
        "representative_area_code": "08201",
    },
    {
        "prefecture_code": "09",
        "prefecture_name": "栃木県",
        "capital_city": "宇都宮市",
        "representative_area_code": "09201",
    },
    {
        "prefecture_code": "10",
        "prefecture_name": "群馬県",
        "capital_city": "前橋市",
        "representative_area_code": "10201",
    },
    {
        "prefecture_code": "11",
        "prefecture_name": "埼玉県",
        "capital_city": "さいたま市",
        "representative_area_code": "11100",
    },
    {
        "prefecture_code": "12",
        "prefecture_name": "千葉県",
        "capital_city": "千葉市",
        "representative_area_code": "12100",
    },
    {
        "prefecture_code": "13",
        "prefecture_name": "東京都",
        "capital_city": "東京都区部",
        "representative_area_code": "13100",
    },
    {
        "prefecture_code": "14",
        "prefecture_name": "神奈川県",
        "capital_city": "横浜市",
        "representative_area_code": "14100",
    },
    {
        "prefecture_code": "15",
        "prefecture_name": "新潟県",
        "capital_city": "新潟市",
        "representative_area_code": "15100",
    },
    {
        "prefecture_code": "16",
        "prefecture_name": "富山県",
        "capital_city": "富山市",
        "representative_area_code": "16201",
    },
    {
        "prefecture_code": "17",
        "prefecture_name": "石川県",
        "capital_city": "金沢市",
        "representative_area_code": "17201",
    },
    {
        "prefecture_code": "18",
        "prefecture_name": "福井県",
        "capital_city": "福井市",
        "representative_area_code": "18201",
    },
    {
        "prefecture_code": "19",
        "prefecture_name": "山梨県",
        "capital_city": "甲府市",
        "representative_area_code": "19201",
    },
    {
        "prefecture_code": "20",
        "prefecture_name": "長野県",
        "capital_city": "長野市",
        "representative_area_code": "20201",
    },
    {
        "prefecture_code": "21",
        "prefecture_name": "岐阜県",
        "capital_city": "岐阜市",
        "representative_area_code": "21201",
    },
    {
        "prefecture_code": "22",
        "prefecture_name": "静岡県",
        "capital_city": "静岡市",
        "representative_area_code": "22100",
    },
    {
        "prefecture_code": "23",
        "prefecture_name": "愛知県",
        "capital_city": "名古屋市",
        "representative_area_code": "23100",
    },
    {"prefecture_code": "24", "prefecture_name": "三重県", "capital_city": "津市", "representative_area_code": "24201"},
    {
        "prefecture_code": "25",
        "prefecture_name": "滋賀県",
        "capital_city": "大津市",
        "representative_area_code": "25201",
    },
    {
        "prefecture_code": "26",
        "prefecture_name": "京都府",
        "capital_city": "京都市",
        "representative_area_code": "26100",
    },
    {
        "prefecture_code": "27",
        "prefecture_name": "大阪府",
        "capital_city": "大阪市",
        "representative_area_code": "27100",
    },
    {
        "prefecture_code": "28",
        "prefecture_name": "兵庫県",
        "capital_city": "神戸市",
        "representative_area_code": "28100",
    },
    {
        "prefecture_code": "29",
        "prefecture_name": "奈良県",
        "capital_city": "奈良市",
        "representative_area_code": "29201",
    },
    {
        "prefecture_code": "30",
        "prefecture_name": "和歌山県",
        "capital_city": "和歌山市",
        "representative_area_code": "30201",
    },
    {
        "prefecture_code": "31",
        "prefecture_name": "鳥取県",
        "capital_city": "鳥取市",
        "representative_area_code": "31201",
    },
    {
        "prefecture_code": "32",
        "prefecture_name": "島根県",
        "capital_city": "松江市",
        "representative_area_code": "32201",
    },
    {
        "prefecture_code": "33",
        "prefecture_name": "岡山県",
        "capital_city": "岡山市",
        "representative_area_code": "33100",
    },
    {
        "prefecture_code": "34",
        "prefecture_name": "広島県",
        "capital_city": "広島市",
        "representative_area_code": "34100",
    },
    {
        "prefecture_code": "35",
        "prefecture_name": "山口県",
        "capital_city": "山口市",
        "representative_area_code": "35203",
    },
    {
        "prefecture_code": "36",
        "prefecture_name": "徳島県",
        "capital_city": "徳島市",
        "representative_area_code": "36201",
    },
    {
        "prefecture_code": "37",
        "prefecture_name": "香川県",
        "capital_city": "高松市",
        "representative_area_code": "37201",
    },
    {
        "prefecture_code": "38",
        "prefecture_name": "愛媛県",
        "capital_city": "松山市",
        "representative_area_code": "38201",
    },
    {
        "prefecture_code": "39",
        "prefecture_name": "高知県",
        "capital_city": "高知市",
        "representative_area_code": "39201",
    },
    {
        "prefecture_code": "40",
        "prefecture_name": "福岡県",
        "capital_city": "福岡市",
        "representative_area_code": "40130",
    },
    {
        "prefecture_code": "41",
        "prefecture_name": "佐賀県",
        "capital_city": "佐賀市",
        "representative_area_code": "41201",
    },
    {
        "prefecture_code": "42",
        "prefecture_name": "長崎県",
        "capital_city": "長崎市",
        "representative_area_code": "42201",
    },
    {
        "prefecture_code": "43",
        "prefecture_name": "熊本県",
        "capital_city": "熊本市",
        "representative_area_code": "43100",
    },
    {
        "prefecture_code": "44",
        "prefecture_name": "大分県",
        "capital_city": "大分市",
        "representative_area_code": "44201",
    },
    {
        "prefecture_code": "45",
        "prefecture_name": "宮崎県",
        "capital_city": "宮崎市",
        "representative_area_code": "45201",
    },
    {
        "prefecture_code": "46",
        "prefecture_name": "鹿児島県",
        "capital_city": "鹿児島市",
        "representative_area_code": "46201",
    },
    {
        "prefecture_code": "47",
        "prefecture_name": "沖縄県",
        "capital_city": "那覇市",
        "representative_area_code": "47201",
    },
]

PREFECTURE_BY_CODE: dict[str, Prefecture] = {p["prefecture_code"]: p for p in PREFECTURES}

SPECIAL_REPRESENTATIVE_AREA_HISTORY: list[RepresentativeAreaHistoryRow] = [
    {
        "prefecture_code": "11",
        "area_code": "11204",
        "valid_from_year": 2000,
        "valid_to_year": 2000,
        "note": "浦和市【~2001年4月】",
    },
    {
        "prefecture_code": "11",
        "area_code": "11244",
        "valid_from_year": 2001,
        "valid_to_year": 2002,
        "note": "さいたま市【2001年5月~2003年3月】",
    },
    {
        "prefecture_code": "11",
        "area_code": "11100",
        "valid_from_year": 2003,
        "valid_to_year": None,
        "note": "さいたま市",
    },
    {
        "prefecture_code": "15",
        "area_code": "15201",
        "valid_from_year": 2000,
        "valid_to_year": 2006,
        "note": "新潟市【~2007年3月】",
    },
    {"prefecture_code": "15", "area_code": "15100", "valid_from_year": 2007, "valid_to_year": None, "note": "新潟市"},
    {
        "prefecture_code": "22",
        "area_code": "22201",
        "valid_from_year": 2000,
        "valid_to_year": 2004,
        "note": "静岡市【~2005年3月】",
    },
    {"prefecture_code": "22", "area_code": "22100", "valid_from_year": 2005, "valid_to_year": None, "note": "静岡市"},
    {
        "prefecture_code": "33",
        "area_code": "33201",
        "valid_from_year": 2000,
        "valid_to_year": 2008,
        "note": "岡山市【~2009年3月】",
    },
    {"prefecture_code": "33", "area_code": "33100", "valid_from_year": 2009, "valid_to_year": None, "note": "岡山市"},
    {
        "prefecture_code": "43",
        "area_code": "43201",
        "valid_from_year": 2000,
        "valid_to_year": 2011,
        "note": "熊本市【~2012年3月】",
    },
    {"prefecture_code": "43", "area_code": "43100", "valid_from_year": 2012, "valid_to_year": None, "note": "熊本市"},
]
SPECIAL_REPRESENTATIVE_PREFECTURE_CODES = {row["prefecture_code"] for row in SPECIAL_REPRESENTATIVE_AREA_HISTORY}


def build_representative_area_history() -> list[RepresentativeAreaHistoryRow]:
    history: list[RepresentativeAreaHistoryRow] = [
        {
            "prefecture_code": pref["prefecture_code"],
            "area_code": pref["representative_area_code"],
            "valid_from_year": 2000,
            "valid_to_year": None,
            "note": pref["capital_city"],
        }
        for pref in PREFECTURES
        if pref["prefecture_code"] not in SPECIAL_REPRESENTATIVE_PREFECTURE_CODES
    ]
    history.extend(SPECIAL_REPRESENTATIVE_AREA_HISTORY)
    history.sort(key=lambda row: (row["prefecture_code"], row["valid_from_year"], row["area_code"]))
    return history


REPRESENTATIVE_AREA_HISTORY = build_representative_area_history()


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


def find_item_candidates(meta: JsonObject, item_codes: list[str]) -> dict[str, ItemValidation]:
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
                "is_primary_target": item_code in {"01001", "1001"},
                "include_in_dashboard": False,
                "note": "対象表のメタ情報に品目コードが見つかりません。",
            }
            continue

        obj, cls = match
        item_name = str(cls.get("@name", item_code))
        dimension_id = str(obj.get("@id") or "")
        include = "米" in item_name
        result[item_code] = {
            "item_code": item_code,
            "item_name": item_name,
            "status": "found",
            "validation_status": "found",
            "dimension_id": dimension_id,
            "dimension_name": str(obj.get("@name", "")),
            "filter_param": filter_param_for_dimension(dimension_id),
            "is_primary_target": item_code in {"01001", "1001"},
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
) -> PublicPayload:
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
