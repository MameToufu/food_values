#!/usr/bin/env python3
from __future__ import annotations

import re
import subprocess
from pathlib import Path

FORBIDDEN_FILE_PATTERNS = (
    re.compile(r"(^|/)\.env($|\.)"),
    re.compile(r"(^|/)config\.local\.json$"),
    re.compile(r"(^|/)secrets?/"),
    re.compile(r"(^|/)SECRET/"),
    re.compile(r"\.(pem|key|p12|pfx)$", re.IGNORECASE),
)
DIRECT_ENV_PATTERNS = (
    'os.environ.get("E_STAT_APP_ID")',
    "os.environ.get('E_STAT_APP_ID')",
    'os.getenv("E_STAT_APP_ID")',
    "os.getenv('E_STAT_APP_ID')",
)
CONTENT_SCAN_EXEMPT_FILES = {
    "scripts/check_secrets.py",
    "work/rice_price_api/tests/test_check_secrets.py",
}
APP_ID_ASSIGNMENT_RE = re.compile(r"\b(?:export\s+)?E_STAT_APP_ID\s*=\s*([\"']?)([^\"'\s#]+)\1")
APP_ID_YAML_RE = re.compile(r"\bE_STAT_APP_ID\s*:\s*([\"']?)([^\"'\s#]+)\1")
APP_ID_QUERY_RE = re.compile(r"[?&]appId=([^&#\s]+)", re.IGNORECASE)
PLACEHOLDER_VALUES = {
    "",
    "your-app-id",
    "your-estat-app-id",
    "example",
    "example-app-id",
    "dummy",
    "dummy-app-id",
    "env-app-id",
    "file-app-id",
    "test",
    "test-app-id",
    "<your-app-id>",
    "<your-estat-app-id>",
}


def git_candidate_files(project_root: Path) -> list[str]:
    # The command is fixed; project_root only selects the repository inspected by this local checker.
    result = subprocess.run(  # noqa: S603
        ["git", "-C", str(project_root), "ls-files", "--cached", "--others", "--exclude-standard"],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
    )
    return [line for line in result.stdout.splitlines() if line]


def is_placeholder(value: str) -> bool:
    normalized = value.strip().strip("\"'").replace("\\n", "").lower()
    return normalized in PLACEHOLDER_VALUES or normalized.startswith("your-")


def is_forbidden_file(path: str) -> bool:
    if path == ".env.example":
        return False
    return any(pattern.search(path) for pattern in FORBIDDEN_FILE_PATTERNS)


def should_skip_content_scan(path: str) -> bool:
    return (
        path in CONTENT_SCAN_EXEMPT_FILES
        or path.endswith(".pyc")
        or "/__pycache__/" in path
        or path.startswith(".git/")
    )


def find_secret_issues(project_root: Path, files: list[str] | None = None) -> list[str]:
    candidates = files if files is not None else git_candidate_files(project_root)
    issues: list[str] = []

    for relative_path in candidates:
        path = relative_path.replace("\\", "/")
        absolute_path = project_root / relative_path

        if is_forbidden_file(path):
            issues.append(f"{relative_path}: Git 管理対象にしてはいけないファイルです。")

        if should_skip_content_scan(path) or not absolute_path.is_file():
            continue

        try:
            text = absolute_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        if path != "work/rice_price_api/settings.py":
            for pattern in DIRECT_ENV_PATTERNS:
                if pattern in text:
                    issues.append(f"{relative_path}: 設定ローダー以外で E_STAT_APP_ID を直接参照しています。")
                    break

        for match in APP_ID_ASSIGNMENT_RE.finditer(text):
            value = match.group(2)
            if not is_placeholder(value):
                issues.append(f"{relative_path}: E_STAT_APP_ID に実値らしい代入があります。")
                break

        for match in APP_ID_YAML_RE.finditer(text):
            value = match.group(2)
            if not is_placeholder(value):
                issues.append(f"{relative_path}: E_STAT_APP_ID に実値らしい代入があります。")
                break

        for match in APP_ID_QUERY_RE.finditer(text):
            value = match.group(1)
            if not is_placeholder(value):
                issues.append(f"{relative_path}: appId クエリに実値らしい値があります。")
                break

    return issues


def main() -> int:
    project_root = Path(__file__).resolve().parents[1]
    issues = find_secret_issues(project_root)
    if issues:
        print("秘密情報チェックに失敗しました。")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("秘密情報チェックに問題はありません。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
