from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ENV_FILE_NAME = ".env"
E_STAT_APP_ID_KEY = "E_STAT_APP_ID"
PLACEHOLDER_APP_IDS = {
    "your-app-id",
    "your-estat-app-id",
    "example",
    "example-app-id",
    "dummy",
    "dummy-app-id",
    "test",
    "test-app-id",
}


class SettingsError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    e_stat_app_id: str


def project_root_from_here() -> Path:
    return Path(__file__).resolve().parents[2]


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        values[key] = value
    return values


def load_settings(project_root: Path | None = None) -> Settings:
    root = project_root or project_root_from_here()
    env_values = parse_env_file(root / ENV_FILE_NAME)
    app_id = os.environ.get(E_STAT_APP_ID_KEY) or env_values.get(E_STAT_APP_ID_KEY)

    if app_id is not None:
        app_id = app_id.strip()

    if not app_id:
        raise SettingsError(".env または環境変数に E_STAT_APP_ID を設定してください。")
    if app_id.strip("\"'").lower() in PLACEHOLDER_APP_IDS or app_id.lower().startswith("your-"):
        raise SettingsError("E_STAT_APP_ID appears to be a placeholder value.")

    return Settings(e_stat_app_id=app_id)
