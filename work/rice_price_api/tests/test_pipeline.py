import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rice_pipeline import (
    build_public_payload,
    find_item_candidates,
    get_code_name,
    normalize_stat_values,
)


META_FIXTURE = {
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


STATS_FIXTURE = {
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


class RicePipelineTests(unittest.TestCase):
    def test_find_item_candidates_detects_requested_item_codes(self):
        candidates = find_item_candidates(META_FIXTURE, ["1001", "1002", "9999"])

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
        meta = {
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
        stats = {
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

    def test_build_public_payload_contains_manifest_items_and_prices(self):
        item_validation = find_item_candidates(META_FIXTURE, ["1001", "1002"])
        rows = normalize_stat_values(META_FIXTURE, [STATS_FIXTURE])
        payload = build_public_payload(
            meta=META_FIXTURE,
            item_validation=item_validation,
            rows=rows,
            retrieved_at="2026-06-22T12:00:00Z",
            source_url="https://www.e-stat.go.jp/dbview?sid=0003420453",
        )

        self.assertEqual(payload["manifest"]["stats_data_id"], "0003420453")
        self.assertEqual(payload["manifest"]["year_range"], {"start": 2025, "end": 2025})
        self.assertEqual(payload["items"][0]["item_code"], "1001")
        self.assertTrue(payload["items"][0]["include_in_dashboard"])
        self.assertEqual(payload["prices_annual"][2]["item_code"], "1002")

        encoded = json.dumps(payload["prices_annual"], ensure_ascii=False)
        self.assertIn("東京都区部", encoded)

    def test_get_code_name_returns_code_when_metadata_is_missing(self):
        self.assertEqual(get_code_name(META_FIXTURE, "cat01", "9999"), "9999")


if __name__ == "__main__":
    unittest.main()
