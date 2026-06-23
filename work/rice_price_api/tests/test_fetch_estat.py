import tempfile
import unittest
from email.message import Message
from pathlib import Path
from typing import cast
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from work.rice_price_api import fetch_estat
from work.rice_price_api.rice_pipeline import JsonObject, PublicPayload


class FakeResponse:
    def __init__(self, payload: bytes):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self) -> bytes:
        return self.payload


class FetchEstatTests(unittest.TestCase):
    def test_request_json_returns_object_payload(self):
        with patch("work.rice_price_api.fetch_estat.urlopen", return_value=FakeResponse(b'{"ok": true}')):
            payload = fetch_estat.request_json("getMetaInfo", {"appId": "secret", "statsDataId": "1"}, retries=1)

        self.assertEqual(payload, {"ok": True})

    def test_request_json_retries_http_url_timeout_and_json_errors_without_waiting(self):
        errors = [
            HTTPError("https://example.test", 500, "error", hdrs=Message(), fp=None),
            URLError("temporary"),
            TimeoutError("timeout"),
            FakeResponse(b"{invalid-json"),
            FakeResponse(b'{"ok": true}'),
        ]

        def fail_then_succeed(*args, **kwargs):
            item = errors.pop(0)
            if isinstance(item, Exception):
                raise item
            return item

        with (
            patch("work.rice_price_api.fetch_estat.urlopen", side_effect=fail_then_succeed),
            patch("work.rice_price_api.fetch_estat.time.sleep") as sleep,
        ):
            payload = fetch_estat.request_json("getStatsData", {"appId": "secret"}, retries=5, sleep_seconds=0)

        self.assertEqual(payload, {"ok": True})
        self.assertEqual(sleep.call_count, 4)

    def test_request_json_raises_without_leaking_app_id(self):
        with (
            patch("work.rice_price_api.fetch_estat.urlopen", side_effect=URLError("network")),
            patch("work.rice_price_api.fetch_estat.time.sleep"),
            self.assertRaises(RuntimeError) as ctx,
        ):
            fetch_estat.request_json("getStatsData", {"appId": "secret-app-id"}, retries=1)

        self.assertNotIn("secret-app-id", str(ctx.exception))

    def test_api_status_helpers_detect_error_status(self):
        payload: JsonObject = {"GET_STATS_DATA": {"RESULT": {"STATUS": "100", "ERROR_MSG": "bad request"}}}

        self.assertEqual(fetch_estat.api_result_status(payload, "GET_STATS_DATA"), ("100", "bad request"))
        with self.assertRaisesRegex(RuntimeError, "STATUS=100"):
            fetch_estat.assert_api_success(payload, "GET_STATS_DATA")

    def test_next_key_returns_none_for_missing_empty_or_zero(self):
        self.assertIsNone(fetch_estat.next_key({}))
        self.assertIsNone(
            fetch_estat.next_key({"GET_STATS_DATA": {"STATISTICAL_DATA": {"RESULT_INF": {"NEXT_KEY": ""}}}})
        )
        self.assertIsNone(
            fetch_estat.next_key({"GET_STATS_DATA": {"STATISTICAL_DATA": {"RESULT_INF": {"NEXT_KEY": "0"}}}})
        )

    def test_fetch_all_stats_pages_uses_meta_get_flag_n_and_stops_at_next_key_end(self):
        payloads = [
            {"GET_STATS_DATA": {"RESULT": {"STATUS": "0"}, "STATISTICAL_DATA": {"RESULT_INF": {"NEXT_KEY": "101"}}}},
            {"GET_STATS_DATA": {"RESULT": {"STATUS": "0"}, "STATISTICAL_DATA": {"RESULT_INF": {"NEXT_KEY": "0"}}}},
        ]
        seen_params = []

        def fake_request(endpoint, params):
            seen_params.append(params)
            return payloads.pop(0)

        with patch("work.rice_price_api.fetch_estat.request_json", side_effect=fake_request):
            pages = fetch_estat.fetch_all_stats_pages("app-id", "stats-id", "cdCat01", "01001", 100, min_year=2002)

        self.assertEqual(len(pages), 2)
        self.assertEqual([params["metaGetFlg"] for params in seen_params], ["N", "N"])
        self.assertEqual(seen_params[1]["startPosition"], "101")
        self.assertEqual(seen_params[0]["cdTimeFrom"], "2002000000")

    def test_fetch_all_stats_pages_raises_api_status_error(self):
        with (
            patch(
                "work.rice_price_api.fetch_estat.request_json",
                return_value={"GET_STATS_DATA": {"RESULT": {"STATUS": "100", "ERROR_MSG": "bad"}}},
            ),
            self.assertRaisesRegex(RuntimeError, "STATUS=100"),
        ):
            fetch_estat.fetch_all_stats_pages("app-id", "stats-id", "cdCat01", "01001", 100)

    def test_resolve_project_path_uses_project_root_for_relative_paths(self):
        root = Path("/repo")

        self.assertEqual(
            fetch_estat.resolve_project_path("outputs/rice-dashboard/data", root),
            root / "outputs/rice-dashboard/data",
        )
        self.assertEqual(fetch_estat.resolve_project_path("/tmp/public", root), Path("/tmp/public"))

    def test_publish_public_payload_does_not_modify_public_dir_when_validation_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            public_dir = Path(tmpdir) / "public"
            raw_dir = Path(tmpdir) / "raw"
            public_dir.mkdir()
            existing = public_dir / "manifest.json"
            existing.write_text('{"existing":true}\n', encoding="utf-8")
            payload: PublicPayload = cast(
                PublicPayload,
                {
                    "manifest": {
                        "schema_version": "1.0.0",
                        "retrieved_at": "2026-06-22T12:00:00Z",
                        "generated_at": "2026-06-22T12:00:00Z",
                        "stats_data_id": "0003420453",
                        "source_table_name": "小売物価統計調査",
                        "source_url": "https://example.test",
                        "default_prefecture_code": "13",
                        "target_items": ["1001"],
                        "year_range": None,
                        "record_count": 1,
                        "files": {
                            "manifest": "/data/manifest.json",
                            "items": "/data/items.json",
                            "prefectures": "/data/prefectures.json",
                            "prices_annual": "/data/prices.annual.json",
                            "representative_areas": "/data/representative_areas.json",
                        },
                        "notes": [],
                    },
                    "items": [
                        {
                            "item_code": "1001",
                            "item_name": "うるち米",
                            "validation_status": "found",
                            "is_primary_target": True,
                            "include_in_dashboard": True,
                            "note": "",
                        }
                    ],
                    "prefectures": [],
                    "representative_areas": [],
                    "prices_annual": [],
                },
            )

            result = fetch_estat.publish_public_payload(raw_dir, public_dir, payload)
            manifest_text = existing.read_text(encoding="utf-8")

        self.assertEqual(result.exit_code, 1)
        self.assertTrue(result.errors)
        self.assertEqual(manifest_text, '{"existing":true}\n')


if __name__ == "__main__":
    unittest.main()
