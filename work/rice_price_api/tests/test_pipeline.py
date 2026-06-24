import json
import math
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from typing import Any, cast

from work.rice_price_api.rice_pipeline import (
    DEFAULT_PIPELINE_CONFIG_PATH,
    PUBLIC_DATA_SCHEMA_PATH,
    AnnualPriceRow,
    JsonObject,
    PublicPayload,
    build_public_payload,
    find_item_candidates,
    get_code_name,
    load_master_data,
    load_pipeline_config,
    normalize_stat_values,
    prefecture_for_area_year,
    validate_master_data,
    validate_public_payload,
    validate_public_payload_schema,
)

META_FIXTURE: JsonObject = {
    "GET_META_INFO": {
        "METADATA_INF": {
            "TABLE_INF": {"@id": "0003420453", "STAT_NAME": "小売物価統計調査"},
            "CLASS_INF": {
                "CLASS_OBJ": [
                    {
                        "@id": "cat01",
                        "@name": "品目",
                        "CLASS": [
                            {"@code": "1001", "@name": "うるち米"},
                            {"@code": "1002", "@name": "もち米"},
                        ],
                    },
                    {
                        "@id": "area",
                        "@name": "地域",
                        "CLASS": [
                            {"@code": "01100", "@name": "札幌市"},
                            {"@code": "13100", "@name": "東京都区部"},
                        ],
                    },
                    {
                        "@id": "time",
                        "@name": "時間軸",
                        "CLASS": [{"@code": "2025000000", "@name": "2025年"}],
                    },
                ]
            },
        }
    }
}


STATS_FIXTURE: JsonObject = {
    "GET_STATS_DATA": {
        "STATISTICAL_DATA": {
            "DATA_INF": {
                "VALUE": [
                    {
                        "@cat01": "1001",
                        "@area": "01100",
                        "@time": "2025000000",
                        "@unit": "円",
                        "$": "4180",
                    },
                    {
                        "@cat01": "1001",
                        "@area": "13100",
                        "@time": "2025000000",
                        "@unit": "円",
                        "$": "4520",
                    },
                    {
                        "@cat01": "1002",
                        "@area": "01100",
                        "@time": "2025000000",
                        "@unit": "円",
                        "$": "5100",
                    },
                ]
            }
        }
    }
}


def complete_prefectural_rows(item_code: str = "1001", year: int = 2025) -> list[AnnualPriceRow]:
    return [
        {
            "source_stats_data_id": "0003420453",
            "source_table_name": "小売物価統計調査",
            "item_code": item_code,
            "item_name": "うるち米",
            "year": year,
            "area_code": f"area{i:02d}",
            "area_name": f"area{i:02d}",
            "prefecture_code": f"{i + 1:02d}",
            "prefecture_name": f"prefecture{i + 1:02d}",
            "period_type": "annual_average",
            "price_yen": 1000 + i,
            "unit": "円",
            "is_prefectural_capital": True,
        }
        for i in range(47)
    ]


class RicePipelineTests(unittest.TestCase):
    def assert_prefecture_name_for_area_year(self, area_code: str, year: int, prefecture_name: str) -> None:
        prefecture = prefecture_for_area_year(area_code, year)
        self.assertIsNotNone(prefecture)
        assert prefecture is not None
        self.assertEqual(prefecture["prefecture_name"], prefecture_name)

    def test_prefecture_for_area_year_uses_representative_area_history(self):
        self.assert_prefecture_name_for_area_year("11204", 2000, "埼玉県")
        self.assert_prefecture_name_for_area_year("11244", 2002, "埼玉県")
        self.assert_prefecture_name_for_area_year("11100", 2003, "埼玉県")
        self.assert_prefecture_name_for_area_year("43201", 2011, "熊本県")
        self.assert_prefecture_name_for_area_year("43100", 2012, "熊本県")
        self.assertIsNone(prefecture_for_area_year("43201", 2012))
        self.assertIsNone(prefecture_for_area_year("11203", 2025))

    def test_load_pipeline_config_reads_default_config_file(self):
        config = load_pipeline_config(DEFAULT_PIPELINE_CONFIG_PATH)

        self.assertEqual(config["stats_data_id"], "0003420453")
        self.assertEqual(config["target_item_codes"], ["01001", "01002"])
        self.assertEqual(config["raw_dir"], "work/rice_price_api/data/raw")
        self.assertEqual(config["public_dir"], "outputs/rice-dashboard/data")

    def test_load_pipeline_config_rejects_invalid_values(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "config.json"
            path.write_text(
                json.dumps(
                    {
                        "stats_data_id": "",
                        "target_item_codes": [],
                        "primary_item_codes": ["01001"],
                        "dashboard_item_name_keywords": ["米"],
                        "raw_dir": "",
                        "public_dir": "outputs/rice-dashboard/data",
                        "source_url": "https://www.e-stat.go.jp/dbview?sid=0003420453",
                        "api_limit": 0,
                        "min_year": 1800,
                        "default_prefecture_code": "999",
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "stats_data_id"):
                load_pipeline_config(path)

    def test_master_data_is_valid_and_externalized(self):
        prefectures, representative_area_history = load_master_data()

        self.assertEqual(len(prefectures), 47)
        self.assertEqual(validate_master_data(prefectures, representative_area_history), [])
        self.assertTrue(
            any(
                row["prefecture_code"] == "11" and row["area_code"] == "11204" and row["valid_to_year"] == 2000
                for row in representative_area_history
            )
        )

    def test_find_item_candidates_detects_requested_item_codes(self):
        config = load_pipeline_config(DEFAULT_PIPELINE_CONFIG_PATH)
        candidates = find_item_candidates(
            META_FIXTURE,
            ["1001", "1002", "9999"],
            primary_item_codes=config["primary_item_codes"],
            dashboard_item_name_keywords=config["dashboard_item_name_keywords"],
        )

        self.assertEqual(candidates["1001"]["status"], "found")
        self.assertEqual(candidates["1001"]["item_name"], "うるち米")
        self.assertEqual(candidates["1001"]["dimension_id"], "cat01")
        self.assertEqual(candidates["1001"]["filter_param"], "cdCat01")
        self.assertEqual(candidates["1002"]["item_name"], "もち米")
        self.assertEqual(candidates["9999"]["status"], "missing")

    def test_normalize_stat_values_outputs_public_rows(self):
        rows = normalize_stat_values(META_FIXTURE, [STATS_FIXTURE])

        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["item_name"], "うるち米")
        self.assertEqual(rows[0]["prefecture_code"], "01")
        self.assertEqual(rows[0]["prefecture_name"], "北海道")
        self.assertEqual(rows[0]["year"], 2025)
        self.assertEqual(rows[0]["price_yen"], 4180)
        self.assertTrue(rows[0]["is_prefectural_capital"])

    def test_normalize_stat_values_prefers_more_specific_category_dimension(self):
        meta: JsonObject = {
            "GET_META_INFO": {
                "METADATA_INF": {
                    "TABLE_INF": {"@id": "0003420453", "STAT_NAME": "小売物価統計調査"},
                    "CLASS_INF": {
                        "CLASS_OBJ": [
                            {"@id": "cat01", "@name": "品目", "CLASS": [{"@code": "0020", "@name": "米"}]},
                            {
                                "@id": "cat02",
                                "@name": "銘柄",
                                "CLASS": [
                                    {"@code": "01001", "@name": "1001 うるち米(単一原料米,「コシヒカリ」)"},
                                    {"@code": "01002", "@name": "1002 うるち米(単一原料米,「コシヒカリ」以外)"},
                                ],
                            },
                            {"@id": "area", "@name": "地域", "CLASS": [{"@code": "13100", "@name": "東京都区部"}]},
                            {"@id": "time", "@name": "時間軸", "CLASS": [{"@code": "2025000000", "@name": "2025年"}]},
                        ]
                    },
                }
            }
        }
        stats: JsonObject = {
            "GET_STATS_DATA": {
                "STATISTICAL_DATA": {
                    "DATA_INF": {
                        "VALUE": [
                            {"@cat01": "0020", "@cat02": "01001", "@area": "13100", "@time": "2025000000", "$": "5000"},
                            {"@cat01": "0020", "@cat02": "01002", "@area": "13100", "@time": "2025000000", "$": "4800"},
                        ]
                    }
                }
            }
        }

        rows = normalize_stat_values(meta, [stats])

        self.assertEqual([row["item_code"] for row in rows], ["01001", "01002"])
        self.assertEqual(rows[0]["item_name"], "1001 うるち米(単一原料米,「コシヒカリ」)")

    def test_normalize_stat_values_uses_year_specific_representative_area_mapping(self):
        meta: JsonObject = {
            "GET_META_INFO": {
                "METADATA_INF": {
                    "TABLE_INF": {"@id": "0003420453", "STAT_NAME": "小売物価統計調査"},
                    "CLASS_INF": {
                        "CLASS_OBJ": [
                            {"@id": "cat01", "@name": "品目", "CLASS": [{"@code": "01001", "@name": "うるち米"}]},
                            {
                                "@id": "area",
                                "@name": "地域",
                                "CLASS": [
                                    {"@code": "43201", "@name": "熊本市【~2012年3月】"},
                                    {"@code": "43100", "@name": "熊本市"},
                                    {"@code": "11203", "@name": "川口市"},
                                ],
                            },
                            {
                                "@id": "time",
                                "@name": "時間軸",
                                "CLASS": [
                                    {"@code": "2011000000", "@name": "2011年"},
                                    {"@code": "2012000000", "@name": "2012年"},
                                    {"@code": "2025000000", "@name": "2025年"},
                                ],
                            },
                        ]
                    },
                }
            }
        }
        stats: JsonObject = {
            "GET_STATS_DATA": {
                "STATISTICAL_DATA": {
                    "DATA_INF": {
                        "VALUE": [
                            {"@cat01": "01001", "@area": "43201", "@time": "2011000000", "$": "4100"},
                            {"@cat01": "01001", "@area": "43100", "@time": "2012000000", "$": "4200"},
                            {"@cat01": "01001", "@area": "11203", "@time": "2025000000", "$": "4300"},
                        ]
                    }
                }
            }
        }

        rows = normalize_stat_values(meta, [stats])

        self.assertEqual(rows[0]["prefecture_name"], "熊本県")
        self.assertTrue(rows[0]["is_prefectural_capital"])
        self.assertEqual(rows[1]["prefecture_name"], "熊本県")
        self.assertTrue(rows[1]["is_prefectural_capital"])
        self.assertIsNone(rows[2]["prefecture_name"])
        self.assertFalse(rows[2]["is_prefectural_capital"])

    def test_normalize_stat_values_skips_rows_without_parseable_time(self):
        stats: JsonObject = {
            "GET_STATS_DATA": {
                "STATISTICAL_DATA": {
                    "DATA_INF": {
                        "VALUE": [
                            {"@cat01": "1001", "@area": "01100", "$": "4180"},
                        ]
                    }
                }
            }
        }

        rows = normalize_stat_values(META_FIXTURE, [stats])

        self.assertEqual(rows, [])

    def test_build_public_payload_contains_manifest_items_and_prices(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001", "1002"])
        rows = normalize_stat_values(META_FIXTURE, [STATS_FIXTURE])
        payload = build_public_payload(
            meta=META_FIXTURE,
            item_validation=item_validation,
            rows=rows,
            retrieved_at="2026-06-22T12:00:00Z",
            source_url="https://www.e-stat.go.jp/dbview?sid=0003420453",
            default_prefecture_code="13",
        )

        self.assertEqual(payload["manifest"]["stats_data_id"], "0003420453")
        self.assertEqual(payload["manifest"]["record_count"], len(rows))
        self.assertEqual(payload["items"][0]["item_code"], "1001")
        self.assertTrue(payload["items"][0]["include_in_dashboard"])
        self.assertEqual(payload["prices_annual"][2]["item_code"], "1002")

        encoded = json.dumps(payload["prices_annual"], ensure_ascii=False)
        self.assertIn("東京都区部", encoded)

    def test_build_public_payload_excludes_years_before_min_year(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        rows: list[AnnualPriceRow] = [
            {
                "source_stats_data_id": "0003420453",
                "source_table_name": "小売物価統計調査",
                "item_code": "1001",
                "item_name": "うるち米",
                "year": year,
                "area_code": "13100",
                "area_name": "東京都区部",
                "prefecture_code": "13",
                "prefecture_name": "東京都",
                "period_type": "annual_average",
                "price_yen": price,
                "unit": "円",
                "is_prefectural_capital": True,
            }
            for year, price in [(2000, 5827), (2001, 5584), (2002, 2737)]
        ]

        payload = build_public_payload(
            meta=META_FIXTURE,
            item_validation=item_validation,
            rows=rows,
            retrieved_at="2026-06-22T12:00:00Z",
            min_year=2002,
        )

        self.assertEqual([row["year"] for row in payload["prices_annual"]], [2002])
        self.assertEqual(payload["manifest"]["year_range"], {"start": 2002, "end": 2002})
        self.assertEqual(payload["manifest"]["record_count"], 1)

    def test_build_public_payload_exposes_representative_area_history(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        rows = normalize_stat_values(META_FIXTURE, [STATS_FIXTURE])

        payload = build_public_payload(
            meta=META_FIXTURE,
            item_validation=item_validation,
            rows=rows,
            retrieved_at="2026-06-22T12:00:00Z",
        )

        self.assertIn("representative_areas", payload)
        self.assertEqual(payload["manifest"]["files"]["representative_areas"], "/data/representative_areas.json")
        self.assertTrue(
            any(row["area_code"] == "43201" and row["valid_to_year"] == 2011 for row in payload["representative_areas"])
        )

    def test_validate_public_payload_accepts_complete_year_specific_representative_rows(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        rows = complete_prefectural_rows(year=2000)
        payload = build_public_payload(META_FIXTURE, item_validation, rows, "2026-06-22T12:00:00Z")

        self.assertEqual(validate_public_payload(payload), [])

    def test_public_payload_schema_accepts_nullable_public_fields(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        payload = build_public_payload(META_FIXTURE, item_validation, [], "2026-06-22T12:00:00Z")

        errors = validate_public_payload_schema(payload)

        self.assertTrue(PUBLIC_DATA_SCHEMA_PATH.is_file())
        self.assertEqual(errors, [])

    def test_public_payload_schema_rejects_unknown_fields_and_type_mismatches(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        payload = build_public_payload(
            META_FIXTURE,
            item_validation,
            complete_prefectural_rows(),
            "2026-06-22T12:00:00Z",
        )
        broken = deepcopy(payload)
        broken["manifest"]["year_range"] = {"start": "2024", "end": 2025}  # type: ignore[typeddict-item]
        broken["items"][0]["unexpected"] = True  # type: ignore[typeddict-unknown-key]

        errors = validate_public_payload_schema(broken)

        self.assertTrue(any("manifest.year_range.start" in error for error in errors))
        self.assertTrue(any("items.0.unexpected" in error for error in errors))

    def test_validate_public_payload_reports_manifest_and_row_contract_errors(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        rows = complete_prefectural_rows()
        payload = build_public_payload(META_FIXTURE, item_validation, rows, "2026-06-22T12:00:00Z")
        broken = deepcopy(payload)
        broken_json = cast(Any, broken)
        broken_json["manifest"]["record_count"] = 46
        broken_json["manifest"]["year_range"] = {"start": 2024, "end": 2025}
        broken_json["manifest"]["target_items"] = ["9999"]
        broken_json["manifest"]["files"]["items"] = "/data/items-v2.json"
        broken_json["prices_annual"][0]["source_stats_data_id"] = "other"
        broken_json["prices_annual"][0]["unit"] = ""
        broken_json["prices_annual"][1]["year"] = 2026
        broken_json["prices_annual"][2]["prefecture_code"] = "99"
        broken_json["prices_annual"][3]["price_yen"] = math.nan
        broken_json["prices_annual"].append(deepcopy(broken_json["prices_annual"][4]))

        errors = validate_public_payload(broken)

        self.assertTrue(any("manifest.record_count" in error for error in errors))
        self.assertTrue(any("manifest.year_range" in error for error in errors))
        self.assertTrue(any("manifest.target_items" in error for error in errors))
        self.assertTrue(any("manifest.files.items" in error for error in errors))
        self.assertTrue(any("source_stats_data_id" in error for error in errors))
        self.assertTrue(any("unit is empty" in error for error in errors))
        self.assertTrue(any("year is outside manifest.year_range" in error for error in errors))
        self.assertTrue(any("unknown prefecture_code" in error for error in errors))
        self.assertTrue(any("price_yen is not finite" in error for error in errors))
        self.assertTrue(any("duplicate prefectural-capital row" in error for error in errors))

    def test_validate_public_payload_requires_dashboard_items_to_have_data(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001"])
        payload = build_public_payload(META_FIXTURE, item_validation, [], "2026-06-22T12:00:00Z")

        errors = validate_public_payload(payload)

        self.assertTrue(any("include_in_dashboard item has no prices_annual rows" in error for error in errors))

    def test_public_json_files_match_manifest_contract(self):
        data_dir = Path(__file__).resolve().parents[3] / "outputs" / "rice-dashboard" / "data"
        payload = cast(
            PublicPayload,
            {
                "manifest": json.loads((data_dir / "manifest.json").read_text(encoding="utf-8")),
                "items": json.loads((data_dir / "items.json").read_text(encoding="utf-8")),
                "prefectures": json.loads((data_dir / "prefectures.json").read_text(encoding="utf-8")),
                "representative_areas": json.loads(
                    (data_dir / "representative_areas.json").read_text(encoding="utf-8")
                ),
                "prices_annual": json.loads((data_dir / "prices.annual.json").read_text(encoding="utf-8")),
            },
        )

        self.assertEqual(validate_public_payload(payload), [])
        manifest_files = cast(dict[str, str], payload["manifest"]["files"])
        for public_path in manifest_files.values():
            relative_path = public_path.removeprefix("/data/")
            self.assertTrue((data_dir / relative_path).is_file(), public_path)
        included_items = {item["item_code"] for item in payload["items"] if item["include_in_dashboard"]}
        for item_code in included_items:
            years = {row["year"] for row in payload["prices_annual"] if row["item_code"] == item_code}
            for year in years:
                capital_rows = [
                    row
                    for row in payload["prices_annual"]
                    if row["item_code"] == item_code and row["year"] == year and row["is_prefectural_capital"]
                ]
                self.assertEqual(len(capital_rows), 47, f"{item_code} {year}")

    def test_get_code_name_returns_code_when_metadata_is_missing(self):
        self.assertEqual(get_code_name(META_FIXTURE, "cat01", "9999"), "9999")


if __name__ == "__main__":
    unittest.main()
