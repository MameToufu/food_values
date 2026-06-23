#!/usr/bin/env python3
from __future__ import annotations

import argparse
import stat
import subprocess
import sys
from pathlib import Path

HOOKS = (
    Path(".githooks/pre-commit"),
    Path(".githooks/commit-msg"),
)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def make_executable(path: Path) -> None:
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def current_hooks_path(root: Path) -> str | None:
    result = subprocess.run(
        ("git", "config", "--get", "core.hooksPath"),  # noqa: S607
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    value = result.stdout.strip()
    return value or None


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install repository Git hooks.")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing core.hooksPath setting.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    root = project_root()
    missing_hooks = [str(path) for path in HOOKS if not (root / path).exists()]
    if missing_hooks:
        print("hook ファイルが見つかりません:", file=sys.stderr)
        for path in missing_hooks:
            print(f"- {path}", file=sys.stderr)
        return 1

    for hook in HOOKS:
        make_executable(root / hook)

    existing_hooks_path = current_hooks_path(root)
    if existing_hooks_path and existing_hooks_path != ".githooks" and not args.force:
        print(
            f"既存の core.hooksPath={existing_hooks_path} を上書きしません。必要なら --force を付けてください。",
            file=sys.stderr,
        )
        return 2

    subprocess.run(
        ("git", "config", "core.hooksPath", ".githooks"),  # noqa: S607
        cwd=root,
        check=True,
    )
    print("Git hooks を有効化しました: core.hooksPath=.githooks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
