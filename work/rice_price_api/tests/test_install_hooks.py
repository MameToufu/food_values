import unittest
from unittest.mock import patch

from scripts import install_hooks


class InstallHooksTests(unittest.TestCase):
    def test_refuses_to_overwrite_existing_hooks_path_without_force(self):
        with (
            patch("scripts.install_hooks.project_root", return_value=install_hooks.project_root()),
            patch("scripts.install_hooks.current_hooks_path", return_value="custom-hooks"),
            patch("scripts.install_hooks.make_executable"),
            patch("scripts.install_hooks.subprocess.run") as run,
        ):
            exit_code = install_hooks.main([])

        self.assertEqual(exit_code, 2)
        run.assert_not_called()

    def test_force_allows_overwriting_existing_hooks_path(self):
        with (
            patch("scripts.install_hooks.project_root", return_value=install_hooks.project_root()),
            patch("scripts.install_hooks.current_hooks_path", return_value="custom-hooks"),
            patch("scripts.install_hooks.make_executable"),
            patch("scripts.install_hooks.subprocess.run") as run,
        ):
            exit_code = install_hooks.main(["--force"])

        self.assertEqual(exit_code, 0)
        run.assert_called()


if __name__ == "__main__":
    unittest.main()
