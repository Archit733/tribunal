"""Reads keys and codes from the environment, or else from a local file that Git ignores."""

import os
from pathlib import Path

ENV_FILE = Path(".env")


def read_secret(name: str, env_file: Path = ENV_FILE) -> str:
    value = os.environ.get(name, "")
    if not value and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key, _, rest = line.partition("=")
            if key.strip() == name:
                value = rest
    value = value.strip().strip("\"'").strip()
    if not value:
        raise SystemExit(f"{name} is missing. Set it in the environment or in {env_file.name}.")
    return value
