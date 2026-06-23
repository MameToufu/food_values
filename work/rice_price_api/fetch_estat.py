from __future__ import annotations

import argparse
import json
import sys
import time
from collections.abc import Mapping
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from rice_pipeline import (
    DEFAULT_PIPELINE_CONFIG_PATH,
    JsonObject,
    build_public_payload,
    find_item_candidates,
    load_pipeline_config,
    normalize_stat_values,
    now_utc_iso,
    validate_public_payload,
    write_json,
    write_public_json,
)
from settings import SettingsError, load_settings

API_BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"


def request_json(endpoint: str, params: Mapping[str, str | int], retries: int = 3) -> JsonObject:
    url = f"{API_BASE}/{endpoint}?{urlencode(params)}"
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            # API_BASE is a fixed HTTPS e-Stat endpoint.
            with urlopen(url, timeout=60) as response:  # noqa: S310
                payload = json.loads(response.read().decode("utf-8"))
                if not isinstance(payload, dict):
                    raise RuntimeError(f"API response root is not an object: {endpoint}")
                return payload
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"API request failed: {endpoint}: {last_error}") from last_error


def api_result_status(payload: JsonObject, root_key: str) -> tuple[str, str]:
    root = payload.get(root_key)
    result = root.get("RESULT") if isinstance(root, dict) else {}
    if not isinstance(result, dict):
        result = {}
    return str(result.get("STATUS", "")), str(result.get("ERROR_MSG", ""))


def assert_api_success(payload: JsonObject, root_key: str) -> None:
    status, message = api_result_status(payload, root_key)
    if status and status != "0":
        raise RuntimeError(f"e-Stat API returned STATUS={status}: {message}")


def next_key(stats_payload: JsonObject) -> str | None:
    root = stats_payload.get("GET_STATS_DATA")
    statistical_data = root.get("STATISTICAL_DATA") if isinstance(root, dict) else {}
    result_inf = statistical_data.get("RESULT_INF") if isinstance(statistical_data, dict) else {}
    if not isinstance(result_inf, dict):
        result_inf = {}
    value = result_inf.get("NEXT_KEY")
    if value in (None, "", "0"):
        return None
    return str(value)


def fetch_all_stats_pages(
    app_id: str, stats_data_id: str, filter_param: str, item_code: str, limit: int, min_year: int | None = None
) -> list[JsonObject]:
    pages: list[JsonObject] = []
    start_position = None
    while True:
        params: dict[str, str | int] = {
            "appId": app_id,
            "lang": "J",
            "statsDataId": stats_data_id,
            filter_param: item_code,
            "metaGetFlg": "Y",
            "explanationGetFlg": "N",
            "limit": str(limit),
        }
        if min_year is not None:
            params["cdTimeFrom"] = f"{min_year}000000"
        if start_position:
            params["startPosition"] = start_position
        payload = request_json("getStatsData", params)
        assert_api_success(payload, "GET_STATS_DATA")
        pages.append(payload)
        start_position = next_key(payload)
        if not start_position:
            return pages


def run(args: argparse.Namespace) -> int:
    try:
        settings = load_settings()
    except SettingsError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    app_id = settings.e_stat_app_id
    config = load_pipeline_config(Path(args.config))

    stats_data_id = args.stats_data_id or config["stats_data_id"]
    target_item_codes = args.items or config["target_item_codes"]
    primary_item_codes = args.primary_items or config["primary_item_codes"]
    dashboard_keywords = args.dashboard_keywords or config["dashboard_item_name_keywords"]
    raw_dir = Path(args.raw_dir or config["raw_dir"])
    public_dir = Path(args.public_dir or config["public_dir"])
    source_url = args.source_url or config["source_url"]
    api_limit = args.limit if args.limit is not None else config["api_limit"]
    min_year = args.min_year if args.min_year is not None else config["min_year"]
    default_prefecture_code = args.default_prefecture_code or config["default_prefecture_code"]

    raw_dir.mkdir(parents=True, exist_ok=True)
    public_dir.mkdir(parents=True, exist_ok=True)
    retrieved_at = now_utc_iso()

    meta = request_json(
        "getMetaInfo",
        {
            "appId": app_id,
            "lang": "J",
            "statsDataId": stats_data_id,
            "explanationGetFlg": "N",
        },
    )
    assert_api_success(meta, "GET_META_INFO")
    write_json(raw_dir / f"meta_{stats_data_id}.json", meta)

    item_validation = find_item_candidates(
        meta,
        target_item_codes,
        primary_item_codes=primary_item_codes,
        dashboard_item_name_keywords=dashboard_keywords,
    )
    write_json(raw_dir / "item_validation.json", item_validation)

    all_pages: list[JsonObject] = []
    for item_code, validation in item_validation.items():
        if validation["status"] != "found":
            continue
        filter_param = validation["filter_param"]
        if filter_param is None:
            raise RuntimeError(f"Found item has no filter parameter: {item_code}")
        pages = fetch_all_stats_pages(
            app_id=app_id,
            stats_data_id=stats_data_id,
            filter_param=filter_param,
            item_code=item_code,
            limit=api_limit,
            min_year=min_year,
        )
        for index, page in enumerate(pages, start=1):
            write_json(raw_dir / f"stats_{stats_data_id}_{item_code}_page{index:03d}.json", page)
        all_pages.extend(pages)

    rows = normalize_stat_values(meta, all_pages)
    payload = build_public_payload(
        meta=meta,
        item_validation=item_validation,
        rows=rows,
        retrieved_at=retrieved_at,
        source_url=source_url,
        default_prefecture_code=default_prefecture_code,
        min_year=min_year,
    )
    errors = validate_public_payload(payload)
    write_json(raw_dir / "validation_errors.json", errors)
    sizes = write_public_json(public_dir, payload, write_gzip=True)
    write_json(public_dir / "sizes.json", sizes)

    if errors:
        print("Validation completed with warnings/errors:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Wrote public JSON to {public_dir}")
    for name, size in sizes.items():
        print(f"{name}: {size} bytes")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch and normalize e-Stat rice retail price data.")
    parser.add_argument("--config", default=str(DEFAULT_PIPELINE_CONFIG_PATH))
    parser.add_argument("--stats-data-id", default=None)
    parser.add_argument("--items", nargs="+", default=None)
    parser.add_argument("--primary-items", nargs="+", default=None)
    parser.add_argument("--dashboard-keywords", nargs="+", default=None)
    parser.add_argument("--raw-dir", default=None)
    parser.add_argument("--public-dir", default=None)
    parser.add_argument("--source-url", default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--min-year", type=int, default=None)
    parser.add_argument("--default-prefecture-code", default=None)
    return parser.parse_args()


if __name__ == "__main__":
    raise SystemExit(run(parse_args()))
