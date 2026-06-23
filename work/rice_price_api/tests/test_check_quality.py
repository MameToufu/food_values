import sys
import unittest

from scripts.check_quality import checks


class CheckQualityTests(unittest.TestCase):
    def test_includes_dashboard_javascript_tests_in_standard_checks(self):
        commands = dict(checks(fix=False))

        self.assertEqual(commands["Dashboard JS tests"], ("node", "--test", "outputs/rice-dashboard/app.test.js"))

    def test_keeps_python_unit_tests_in_standard_checks(self):
        commands = dict(checks(fix=False))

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
