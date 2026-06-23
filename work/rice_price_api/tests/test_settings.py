import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from work.rice_price_api.settings import SettingsError, load_settings


class SettingsTests(unittest.TestCase):
    def test_load_settings_errors_when_env_file_and_environment_are_missing(self):
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch.dict(os.environ, {}, clear=True),
            self.assertRaises(SettingsError) as ctx,
        ):
            load_settings(project_root=Path(tmpdir))

        self.assertIn(".env または環境変数に E_STAT_APP_ID を設定してください", str(ctx.exception))

    def test_load_settings_reads_e_stat_app_id_from_env_file(self):
        with tempfile.TemporaryDirectory() as tmpdir, patch.dict(os.environ, {}, clear=True):
            Path(tmpdir, ".env").write_text('E_STAT_APP_ID="file-app-id"\n', encoding="utf-8")

            settings = load_settings(project_root=Path(tmpdir))

        self.assertEqual(settings.e_stat_app_id, "file-app-id")

    def test_load_settings_prefers_environment_variable_over_env_file(self):
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch.dict(os.environ, {"E_STAT_APP_ID": "env-app-id"}, clear=True),
        ):
            Path(tmpdir, ".env").write_text("E_STAT_APP_ID=file-app-id\n", encoding="utf-8")

            settings = load_settings(project_root=Path(tmpdir))

        self.assertEqual(settings.e_stat_app_id, "env-app-id")

    def test_load_settings_rejects_placeholder_values(self):
        with tempfile.TemporaryDirectory() as tmpdir, patch.dict(os.environ, {}, clear=True):
            Path(tmpdir, ".env").write_text("E_STAT_APP_ID=your-estat-app-id\n", encoding="utf-8")

            with self.assertRaises(SettingsError) as ctx:
                load_settings(project_root=Path(tmpdir))

        self.assertIn("placeholder", str(ctx.exception))

    def test_load_settings_rejects_blank_environment_value(self):
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch.dict(os.environ, {"E_STAT_APP_ID": "   "}, clear=True),
            self.assertRaises(SettingsError),
        ):
            load_settings(project_root=Path(tmpdir))


if __name__ == "__main__":
    unittest.main()
