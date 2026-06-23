#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

Command = tuple[str, ...]
Check = tuple[str, Command]


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def checks(*, fix: bool) -> tuple[Check, ...]:
    ruff_lint: Command = ("uvx", "ruff", "check", ".", "--fix") if fix else ("uvx", "ruff", "check", ".")
    ruff_format: Command = ("uvx", "ruff", "format", ".") if fix else ("uvx", "ruff", "format", "--check", ".")
    return (
        ("Ruff lint", ruff_lint),
        ("Ruff format", ruff_format),
        ("Pyright", ("uvx", "pyright")),
        ("Secret check", (sys.executable, "scripts/check_secrets.py")),
        (
            "Unit tests",
            (
                sys.executable,
                "-m",
                "unittest",
                "discover",
                "-s",
                "work/rice_price_api/tests",
                "-v",
            ),
        ),
        ("Dashboard JS tests", ("node", "--test", "outputs/rice-dashboard/app.test.js")),
    )


def run_check(name: str, command: Command) -> int:
    print(f"==> {name}")
    result = subprocess.run(command, cwd=project_root(), check=False)  # noqa: S603
    if result.returncode != 0:
        print(f"品質チェックに失敗しました: {name}", file=sys.stderr)
    return result.returncode


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run project quality checks.")
    parser.add_argument("--fix", action="store_true", help="Run Ruff auto-fixes and format before verification.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    for name, command in checks(fix=args.fix):
        exit_code = run_check(name, command)
        if exit_code != 0:
            return exit_code

    print("すべての品質チェックが成功しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
