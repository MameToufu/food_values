import tempfile
import unittest
from pathlib import Path

from scripts.check_secrets import find_secret_issues

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class CheckSecretsTests(unittest.TestCase):
    def test_current_project_files_do_not_report_secret_issues(self):
        issues = find_secret_issues(PROJECT_ROOT)

        self.assertEqual(issues, [])

    def test_real_looking_e_stat_app_id_assignment_is_reported(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / "README.md"
            sample.write_text("E_STAT_APP_ID=real-looking-secret\n", encoding="utf-8")

            issues = find_secret_issues(root, files=["README.md"])

        self.assertTrue(any("E_STAT_APP_ID に実値らしい代入" in issue for issue in issues))

    def test_real_looking_app_id_query_parameter_is_reported(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / "docs.md"
            sample.write_text("https://api.e-stat.go.jp/rest?appId=real-looking-secret\n", encoding="utf-8")

            issues = find_secret_issues(root, files=["docs.md"])

        self.assertTrue(any("appId クエリに実値らしい値" in issue for issue in issues))

    def test_real_looking_yaml_style_e_stat_app_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / "workflow.yml"
            sample.write_text("E_STAT_APP_ID: real-looking-secret\n", encoding="utf-8")

            issues = find_secret_issues(root, files=["workflow.yml"])

        self.assertTrue(any("E_STAT_APP_ID に実値らしい代入" in issue for issue in issues))

    def test_env_example_placeholders_are_allowed(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / ".env.example"
            sample.write_text(
                "E_STAT_APP_ID=your-estat-app-id\nAPI_URL=https://example.test?appId=your-app-id\n",
                encoding="utf-8",
            )

            issues = find_secret_issues(root, files=[".env.example"])

        self.assertEqual(issues, [])

    def test_direct_environment_access_outside_settings_is_reported(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / "fetch_estat.py"
            sample.write_text('os.environ.get("E_STAT_APP_ID")\n', encoding="utf-8")

            issues = find_secret_issues(root, files=["fetch_estat.py"])

        self.assertTrue(any("設定ローダー以外で E_STAT_APP_ID を直接参照" in issue for issue in issues))

    def test_forbidden_secret_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sample = root / ".env"
            sample.write_text("E_STAT_APP_ID=real-looking-secret\n", encoding="utf-8")

            issues = find_secret_issues(root, files=[".env"])

        self.assertTrue(any("Git 管理対象にしてはいけないファイル" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
