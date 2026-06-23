import sys
import unittest

from scripts.check_quality import checks


class CheckQualityTests(unittest.TestCase):
    def test_pins_ruff_and_pyright_versions(self):
        commands = dict(checks(fix=False))

        self.assertEqual(commands["Ruff lint"][:2], ("uvx", "ruff==0.15.18"))
        self.assertEqual(commands["Pyright"], ("uvx", "pyright==1.1.403"))

    def test_includes_dashboard_javascript_tests_in_standard_checks(self):
        commands = dict(checks(fix=False))

        self.assertEqual(commands["Dashboard JS tests"], ("node", "--test", "outputs/rice-dashboard/app.test.js"))

    def test_fast_checks_skip_heavier_pyright_and_dashboard_javascript_tests(self):
        commands = dict(checks(fix=False, fast=True))

        self.assertNotIn("Pyright", commands)
        self.assertNotIn("Dashboard JS tests", commands)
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
