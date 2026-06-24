import sys
import unittest

from scripts.check_quality import checks


class CheckQualityTests(unittest.TestCase):
    def test_pins_ruff_and_pyright_versions(self):
        commands = dict(checks(fix=False))

        self.assertEqual(commands["Ruff lint"][:2], ("uvx", "ruff==0.15.18"))
        self.assertEqual(commands["Pyright"], ("uvx", "pyright==1.1.410"))

    def test_includes_dashboard_react_checks_in_standard_checks(self):
        commands = dict(checks(fix=False))

        dashboard_dir = "apps/rice-dashboard"

        self.assertEqual(commands["Dashboard npm install"], ("npm", "--prefix", dashboard_dir, "ci"))
        self.assertEqual(commands["Dashboard lint"], ("npm", "--prefix", dashboard_dir, "run", "lint"))
        self.assertEqual(commands["Dashboard type check"], ("npm", "--prefix", dashboard_dir, "run", "typecheck"))
        self.assertEqual(commands["Dashboard unit tests"], ("npm", "--prefix", dashboard_dir, "test"))
        self.assertEqual(commands["Dashboard build"], ("npm", "--prefix", dashboard_dir, "run", "build"))
        self.assertEqual(
            commands["Dashboard browser install"],
            ("npm", "--prefix", dashboard_dir, "exec", "playwright", "install", "chromium"),
        )
        self.assertEqual(commands["Dashboard smoke tests"], ("npm", "--prefix", dashboard_dir, "run", "test:e2e"))

    def test_includes_public_json_type_generation_check(self):
        commands = dict(checks(fix=False))

        self.assertEqual(
            commands["Public JSON type generation"],
            (sys.executable, "scripts/generate_public_types.py", "--check"),
        )

    def test_fast_checks_include_dashboard_static_checks_but_skip_heavier_react_checks(self):
        commands = dict(checks(fix=False, fast=True))

        dashboard_dir = "apps/rice-dashboard"

        self.assertNotIn("Pyright", commands)
        self.assertNotIn("Dashboard npm install", commands)
        self.assertEqual(commands["Dashboard lint"], ("npm", "--prefix", dashboard_dir, "run", "lint"))
        self.assertEqual(commands["Dashboard type check"], ("npm", "--prefix", dashboard_dir, "run", "typecheck"))
        self.assertNotIn("Dashboard unit tests", commands)
        self.assertNotIn("Dashboard build", commands)
        self.assertNotIn("Dashboard browser install", commands)
        self.assertNotIn("Dashboard smoke tests", commands)
        self.assertIn("Unit tests", commands)

    def test_keeps_python_unit_tests_in_standard_checks(self):
        commands = dict(checks(fix=False, fast=False))

        self.assertEqual(
            commands["Unit tests"],
            (
                sys.executable,
                "-m",
                "unittest",
                "discover",
                "-s",
                "work/rice_price_api/tests",
                "-v",
            ),
        )


if __name__ == "__main__":
    unittest.main()
