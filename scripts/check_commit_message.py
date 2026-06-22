#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

ALLOWED_TYPES = (
    "feat",
    "fix",
    "refactor",
    "chore",
    "docs",
    "test",
    "build",
    "ci",
    "perf",
    "style",
    "revert",
)

COMMIT_HEADER_PATTERN = re.compile(
    rf"^({'|'.join(ALLOWED_TYPES)})\([a-z0-9._-]+\): .+$",
)
JAPANESE_TEXT_PATTERN = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")


def first_content_line(message: str) -> str:
    for line in message.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped
    return ""


def is_git_generated_message(line: str) -> bool:
    return line.startswith("Merge ") or line.startswith("Revert ")


def validate_commit_message(message: str) -> list[str]:
    header = first_content_line(message)
    if not header:
        return ["コミットメッセージが空です。"]

    if is_git_generated_message(header):
        return []

    errors: list[str] = []
    if not COMMIT_HEADER_PATTERN.fullmatch(header):
        errors.append("1行目は Semantic Commit Message 形式 `type(scope): 日本語の要約` にしてください。")
        errors.append(f"許可 type: {', '.join(ALLOWED_TYPES)}")
        return errors

    summary = header.split(": ", maxsplit=1)[1]
    if not JAPANESE_TEXT_PATTERN.search(summary):
        errors.append("要約には、ひらがな・カタカナ・漢字のいずれかを含む日本語を使用してください。")

    return errors


def validate_commit_message_file(path: Path) -> list[str]:
    return validate_commit_message(path.read_text(encoding="utf-8"))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_commit_message.py <commit-message-file>", file=sys.stderr)
        return 2

    errors = validate_commit_message_file(Path(argv[1]))
    if errors:
        print("コミットメッセージを修正してください:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
