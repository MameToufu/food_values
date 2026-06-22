from __future__ import annotations

import gzip
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STATS_DATA_ID = "0003420453"
SOURCE_URL = "https://www.e-stat.go.jp/dbview?sid=0003420453"

PREFECTURES = [
    {"prefecture_code": "01", "prefecture_name": "北海道", "capital_city": "札幌市", "representative_area_code": "01100"},
    {"prefecture_code": "02", "prefecture_name": "青森県", "capital_city": "青森市", "representative_area_code": "02201"},
    {"prefecture_code": "03", "prefecture_name": "岩手県", "capital_city": "盛岡市", "representative_area_code": "03201"},
    {"prefecture_code": "04", "prefecture_name": "宮城県", "capital_city": "仙台市", "representative_area_code": "04100"},
    {"prefecture_code": "05", "prefecture_name": "秋田県", "capital_city": "秋田市", "representative_area_code": "05201"},
    {"prefecture_code": "06", "prefecture_name": "山形県", "capital_city": "山形市", "representative_area_code": "06201"},
    {"prefecture_code": "07", "prefecture_name": "福島県", "capital_city": "福島市", "representative_area_code": "07201"},
    {"prefecture_code": "08", "prefecture_name": "茨城県", "capital_city": "水戸市", "representative_area_code": "08201"},
    {"prefecture_code": "09", "prefecture_name": "栃木県", "capital_city": "宇都宮市", "representative_area_code": "09201"},
    {"prefecture_code": "10", "prefecture_name": "群馬県", "capital_city": "前橋市", "representative_area_code": "10201"},
    {"prefecture_code": "11", "prefecture_name": "埼玉県", "capital_city": "さいたま市", "representative_area_code": "11100"},
    {"prefecture_code": "12", "prefecture_name": "千葉県", "capital_city": "千葉市", "representative_area_code": "12100"},
    {"prefecture_code": "13", "prefecture_name": "東京都", "capital_city": "東京都区部", "representative_area_code": "13100"},
    {"prefecture_code": "14", "prefecture_name": "神奈川県", "capital_city": "横浜市", "representative_area_code": "14100"},
    {"prefecture_code": "15", "prefecture_name": "新潟県", "capital_city": "新潟市", "representative_area_code": "15100"},
    {"prefecture_code": "16", "prefecture_name": "富山県", "capital_city": "富山市", "representative_area_code": "16201"},
    {"prefecture_code": "17", "prefecture_name": "石川県", "capital_city": "金沢市", "representative_area_code": "17201"},
    {"prefecture_code": "18", "prefecture_name": "福井県", "capital_city": "福井市", "representative_area_code": "18201"},
    {"prefecture_code": "19", "prefecture_name": "山梨県", "capital_city": "甲府市", "representative_area_code": "19201"},
    {"prefecture_code": "20", "prefecture_name": "長野県", "capital_city": "長野市", "representative_area_code": "20201"},
    {"prefecture_code": "21", "prefecture_name": "岐阜県", "capital_city": "岐阜市", "representative_area_code": "21201"},
    {"prefecture_code": "22", "prefecture_name": "静岡県", "capital_city": "静岡市", "representative_area_code": "22100"},
    {"prefecture_code": "23", "prefecture_name": "愛知県", "capital_city": "名古屋市", "representative_area_code": "23100"},
    {"prefecture_code": "24", "prefecture_name": "三重県", "capital_city": "津市", "representative_area_code": "24201"},
    {"prefecture_code": "25", "prefecture_name": "滋賀県", "capital_city": "大津市", "representative_area_code": "25201"},
    {"prefecture_code": "26", "prefecture_name": "京都府", "capital_city": "京都市", "representative_area_code": "26100"},
    {"prefecture_code": "27", "prefecture_name": "大阪府", "capital_city": "大阪市", "representative_area_code": "27100"},
    {"prefecture_code": "28", "prefecture_name": "兵庫県", "capital_city": "神戸市", "representative_area_code": "28100"},
    {"prefecture_code": "29", "prefecture_name": "奈良県", "capital_city": "奈良市", "representative_area_code": "29201"},
    {"prefecture_code": "30", "prefecture_name": "和歌山県", "capital_city": "和歌山市", "representative_area_code": "30201"},
    {"prefecture_code": "31", "prefecture_name": "鳥取県", "capital_city": "鳥取市", "representative_area_code": "31201"},
    {"prefecture_code": "32", "prefecture_name": "島根県", "capital_city": "松江市", "representative_area_code": "32201"},
    {"prefecture_code": "33", "prefecture_name": "岡山県", "capital_city": "岡山市", "representative_area_code": "33100"},
    {"prefecture_code": "34", "prefecture_name": "広島県", "capital_city": "広島市", "representative_area_code": "34100"},
    {"prefecture_code": "35", "prefecture_name": "山口県", "capital_city": "山口市", "representative_area_code": "35203"},
    {"prefecture_code": "36", "prefecture_name": "徳島県", "capital_city": "徳島市", "representative_area_code": "36201"},
    {"prefecture_code": "37", "prefecture_name": "香川県", "capital_city": "高松市", "representative_area_code": "37201"},
    {"prefecture_code": "38", "prefecture_name": "愛媛県", "capital_city": "松山市", "representative_area_code": "38201"},
    {"prefecture_code": "39", "prefecture_name": "高知県", "capital_city": "高知市", "representative_area_code": "39201"},
    {"prefecture_code": "40", "prefecture_name": "福岡県", "capital_city": "福岡市", "representative_area_code": "40130"},
    {"prefecture_code": "41", "prefecture_name": "佐賀県", "capital_city": "佐賀市", "representative_area_code": "41201"},
    {"prefecture_code": "42", "prefecture_name": "長崎県", "capital_city": "長崎市", "representative_area_code": "42201"},
    {"prefecture_code": "43", "prefecture_name": "熊本県", "capital_city": "熊本市", "representative_area_code": "43100"},
    {"prefecture_code": "44", "prefecture_name": "大分県", "capital_city": "大分市", "representative_area_code": "44201"},
    {"prefecture_code": "45", "prefecture_name": "宮崎県", "capital_city": "宮崎市", "representative_area_code": "45201"},
    {"prefecture_code": "46", "prefecture_name": "鹿児島県", "capital_city": "鹿児島市", "representative_area_code": "46201"},
    {"prefecture_code": "47", "prefecture_name": "沖縄県", "capital_city": "那覇市", "representative_area_code": "47201"},
]

AREA_TO_PREFECTURE = {p["representative_area_code"]: p for p in PREFECTURES}


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def class_objects(meta: dict[str, Any]) -> list[dict[str, Any]]:
    class_inf = meta.get("GET_META_INFO", {}).get("METADATA_INF", {}).get("CLASS_INF", {})
    return ensure_list(class_inf.get("CLASS_OBJ"))


def classes_for_dimension(meta: dict[str, Any], dimension_id: str) -> list[dict[str, Any]]:
    for obj in class_objects(meta):
        if obj.get("@id") == dimension_id:
            return ensure_list(obj.get("CLASS"))
    return []


def get_code_name(meta: dict[str, Any], dimension_id: str, code: str) -> str:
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


def table_name(meta: dict[str, Any]) -> str:
    table = meta.get("GET_META_INFO", {}).get("METADATA_INF", {}).get("TABLE_INF", {})
    title = table.get("TITLE")
    if isinstance(title, dict):
        return str(title.get("$") or title.get("@name") or table.get("STAT_NAME") or "")
    if title:
        return str(title)
    return str(table.get("STAT_NAME") or "小売物価統計調査")


def stats_data_id(meta: dict[str, Any]) -> str:
    table = meta.get("GET_META_INFO", {}).get("METADATA_INF", {}).get("TABLE_INF", {})
    return str(table.get("@id") or STATS_DATA_ID)


def find_item_candidates(meta: dict[str, Any], item_codes: list[str]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item_code in item_codes:
        match = None
        for obj in class_objects(meta):
            for cls in ensure_list(obj.get("CLASS")):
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
                "filter_param": None,
                "is_primary_target": item_code == "1001",
                "include_in_dashboard": False,
                "note": "対象表のメタ情報に品目コードが見つかりません。",
            }
            continue

        obj, cls = match
        item_name = str(cls.get("@name", item_code))
        include = "米" in item_name
        result[item_code] = {
            "item_code": item_code,
            "item_name": item_name,
            "status": "found",
            "validation_status": "found",
            "dimension_id": obj.get("@id"),
            "dimension_name": obj.get("@name"),
            "filter_param": filter_param_for_dimension(str(obj.get("@id"))),
            "is_primary_target": item_code == "1001",
            "include_in_dashboard": include,
            "note": "米関連品目として表示対象に含めます。" if include else "取得可能ですが、米関連品目ではないため既定表示から除外します。",
        }
    return result


def extract_values(stats_pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    for page in stats_pages:
        data_inf = page.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {}).get("DATA_INF", {})
        values.extend(ensure_list(data_inf.get("VALUE")))
    return values


def parse_price(value: Any) -> int | float | None:
    if value is None:
        return None
    text = str(value).replace(",", "").strip()
    if not text or text in {"-", "…", "...", "X"}:
        return None
    number = float(text)
    return int(number) if number.is_integer() else number


def parse_year(time_code: str, time_name: str) -> int | None:
    for source in (time_name, time_code):
        digits = "".join(ch for ch in str(source) if ch.isdigit())
        if len(digits) >= 4:
            year = int(digits[:4])
            if 1900 <= year <= 2100:
                return year
    return None


def item_dimension_from_value(value: dict[str, Any]) -> str:
    cat_dimensions = sorted(
        (key[1:] for key in value if key.startswith("@cat") and value.get(key)),
        reverse=True,
    )
    if cat_dimensions:
        return cat_dimensions[0]
    return "tab"


def normalize_stat_values(meta: dict[str, Any], stats_pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for value in extract_values(stats_pages):
        item_dimension = item_dimension_from_value(value)
        item_code = value.get(f"@{item_dimension}") if item_dimension != "tab" else value.get("@tab")
        area_code = str(value.get("@area", ""))
        time_code = str(value.get("@time", ""))
        time_name = get_code_name(meta, "time", time_code)
        year = parse_year(time_code, time_name)
        price = parse_price(value.get("$") or value.get("@value"))
        pref = AREA_TO_PREFECTURE.get(area_code)

        if not item_code or not area_code or year is None:
            continue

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
    meta: dict[str, Any],
    item_validation: dict[str, dict[str, Any]],
    rows: list[dict[str, Any]],
    retrieved_at: str,
    source_url: str = SOURCE_URL,
) -> dict[str, Any]:
    years = sorted({row["year"] for row in rows})
    items = [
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
    files = {
        "manifest": "/data/manifest.json",
        "items": "/data/items.json",
        "prefectures": "/data/prefectures.json",
        "prices_annual": "/data/prices.annual.json",
    }
    manifest = {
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
            "都道府県代表値は県庁所在地の小売価格です。",
            "e-Stat APIキーは公開JSONには含めていません。",
        ],
    }
    return {
        "manifest": manifest,
        "items": items,
        "prefectures": PREFECTURES,
        "prices_annual": rows,
    }


def validate_public_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    seen = set()
    for row in payload.get("prices_annual", []):
        key = (row["year"], row["area_code"], row["item_code"])
        if key in seen:
            errors.append(f"duplicate price row: {key}")
        seen.add(key)
        if row["price_yen"] is not None and not isinstance(row["price_yen"], (int, float)):
            errors.append(f"price_yen is not numeric: {key}")

    included_items = {item["item_code"] for item in payload.get("items", []) if item.get("include_in_dashboard")}
    for item_code in sorted(included_items):
        years = {row["year"] for row in payload.get("prices_annual", []) if row["item_code"] == item_code}
        for year in years:
            capitals = [
                row
                for row in payload.get("prices_annual", [])
                if row["item_code"] == item_code and row["year"] == year and row["is_prefectural_capital"]
            ]
            if len(capitals) not in {0, 47}:
                errors.append(f"{item_code} {year} has {len(capitals)} prefectural-capital rows, expected 47")
    return errors


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_public_json(output_dir: Path, payload: dict[str, Any], write_gzip: bool = True) -> dict[str, int]:
    files = {
        "manifest.json": payload["manifest"],
        "items.json": payload["items"],
        "prefectures.json": payload["prefectures"],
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
