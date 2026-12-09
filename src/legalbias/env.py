"""API keys and model names from the .env file at the repository root.

The file holds KEY=value lines (comments start with #). It is ignored by git, so the keys
never reach the repository. Variables already set in the environment take precedence.
"""
from __future__ import annotations

import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / ".env"


def load_env(path: pathlib.Path = ENV_FILE) -> dict[str, str]:
    """Read path into os.environ (without overwriting) and return what the file defines."""
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip().removeprefix("export ").strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[key] = value
        if value and not os.environ.get(key):
            os.environ[key] = value
    return values


def mask(secret: str) -> str:
    """Show only that a key is set and its last four characters."""
    return f"…{secret[-4:]}" if len(secret) > 8 else "(too short)"
