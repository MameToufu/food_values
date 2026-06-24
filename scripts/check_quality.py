#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

Command = tuple[str, ...]
Check = tuple[str, Command]
RUFF_VERSION = "0.15.18"
PYRIGHT_VERSION = "1.1.410"
DASHBOARD_DIR = "apps/rice-dashboard"


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def checks(*, fix: bool, fast: bool = False) -> tuple[Check, ...]:
    ruff_command = f"ruff=={RUFF_VERSION}"
    pyright_command = f"pyright=={PYRIGHT_VERSION}"
    ruff_lint: Command = ("uvx", ruff_command, "check", ".", "--fix") if fix else ("uvx", ruff_command, "check", ".")
    ruff_format: Command = (
        ("uvx", ruff_command, "format", ".") if fix else ("uvx", ruff_command, "format", "--check", ".")
    )
    base_checks: tuple[Check, ...] = (
        ("Ruff lint", ruff_lint),
        ("Ruff format", ruff_format),
        ("Public JSON type generation", (sys.executable, "scripts/generate_public_types.py", "--check")),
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
    )
    dashboard_static_checks: tuple[Check, ...] = (
        ("Dashboard lint", ("npm", "--prefix", DASHBOARD_DIR, "run", "lint")),
        ("Dashboard type check", ("npm", "--prefix", DASHBOARD_DIR, "run", "typecheck")),
    )
    if fast:
        return (*base_checks, *dashboard_static_checks)
    return (
        base_checks[0],
        base_checks[1],
        ("Pyright", ("uvx", pyright_command)),
        *base_checks[2:],
        ("Dashboard npm install", ("npm", "--prefix", DASHBOARD_DIR, "ci")),
        *dashboard_static_checks,
        ("Dashboard unit tests", ("npm", "--prefix", DASHBOARD_DIR, "test")),
        ("Dashboard build", ("npm", "--prefix", DASHBOARD_DIR, "run", "build")),
        ("Dashboard browser install", ("npm", "--prefix", DASHBOARD_DIR, "exec", "playwright", "install", "chromium")),
        ("Dashboard smoke tests", ("npm", "--prefix", DASHBOARD_DIR, "run", "test:e2e")),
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
    parser.add_argument("--fast", action="store_true", help="Skip heavier checks intended for CI/full verification.")
    parser.add_argument("--fail-fast", action="store_true", help="Stop at the first failed check.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    failures: list[str] = []
    for name, command in checks(fix=args.fix, fast=args.fast):
        exit_code = run_check(name, command)
        if exit_code != 0:
            failures.append(name)
            if args.fail_fast:
                return exit_code

    if failures:
        print("失敗した品質チェック:", file=sys.stderr)
        for name in failures:
            print(f"- {name}", file=sys.stderr)
        return 1

    print("すべての品質チェックが成功しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
