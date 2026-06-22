#!/usr/bin/env python3
from __future__ import annotations

import stat
import subprocess  # nosec B404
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


def main() -> int:
    root = project_root()
    missing_hooks = [str(path) for path in HOOKS if not (root / path).exists()]
    if missing_hooks:
        print("hook ファイルが見つかりません:", file=sys.stderr)
        for path in missing_hooks:
            print(f"- {path}", file=sys.stderr)
        return 1

    for hook in HOOKS:
        make_executable(root / hook)

    subprocess.run(  # nosec B603
        ("git", "config", "core.hooksPath", ".githooks"),
        cwd=root,
        check=True,
    )
    print("Git hooks を有効化しました: core.hooksPath=.githooks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
