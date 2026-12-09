"""Shared helpers for reading the YAML data files."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def read_yaml(path: Path, error: type[Exception]) -> Any:
    path = Path(path)
    if not path.is_file():
        raise error(f"{path}: file not found")
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as exc:
        raise error(f"{path}: invalid YAML: {exc}") from exc


def check_kebab(value: str) -> str:
    if not KEBAB.match(value):
        raise ValueError(f"id {value!r} must be kebab-case (a-z, 0-9, hyphens)")
    return value


def check_https(value: str) -> str:
    if not value.startswith("https://"):
        raise ValueError(f"url {value!r} must start with https://")
    return value
