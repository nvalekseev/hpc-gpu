import copy
from pathlib import Path

import pytest
import yaml

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def valid_routes_data() -> dict:
    with open(FIXTURES / "routes_valid.yaml", encoding="utf-8") as f:
        return copy.deepcopy(yaml.safe_load(f))


@pytest.fixture
def valid_sources_data() -> dict:
    with open(FIXTURES / "sources_valid.yaml", encoding="utf-8") as f:
        return copy.deepcopy(yaml.safe_load(f))


@pytest.fixture
def write_yaml(tmp_path):
    def _write(data: dict, name: str = "data.yaml") -> Path:
        path = tmp_path / name
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
        return path

    return _write

