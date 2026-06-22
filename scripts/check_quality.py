#!/usr/bin/env python3
from __future__ import annotations

import subprocess  # nosec B404
import sys
from pathlib import Path

Command = tuple[str, ...]
Check = tuple[str, Command]

CHECKS: tuple[Check, ...] = (
    ("Ruff lint", ("uvx", "ruff", "check", ".")),
    ("Ruff format", ("uvx", "ruff", "format", "--check", ".")),
    ("Pyright", ("uvx", "pyright")),
    (
        "Bandit",
        (
            "uvx",
            "--from",
            "bandit[toml]",
            "bandit",
            "-c",
            "pyproject.toml",
            "-r",
            "scripts",
            "work/rice_price_api",
        ),
    ),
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


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def run_check(name: str, command: Command) -> int:
    print(f"==> {name}")
    result = subprocess.run(command, cwd=project_root(), check=False)  # nosec
    if result.returncode != 0:
        print(f"品質チェックに失敗しました: {name}", file=sys.stderr)
    return result.returncode


def main() -> int:
    for name, command in CHECKS:
        exit_code = run_check(name, command)
        if exit_code != 0:
            return exit_code

    print("すべての品質チェックが成功しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
