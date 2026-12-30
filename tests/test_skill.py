"""The eu-gpu-access skill must stay consistent with the repository it reads."""

import re
from pathlib import Path
from typing import get_args

import yaml

from eugpu.routes import Cost, Status, load_routes

ROOT = Path(__file__).parent.parent
SKILL_DIR = ROOT / ".claude" / "skills" / "eu-gpu-access"
FILES = [SKILL_DIR / "SKILL.md", SKILL_DIR / "application-outline.md"]


def frontmatter(text: str) -> dict:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end])


def test_frontmatter():
    meta = frontmatter((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
    assert meta["name"] == "eu-gpu-access"
    assert 50 < len(meta["description"]) <= 1024


def test_mentioned_paths_exist():
    for f in FILES:
        for path in re.findall(r"`((?:data|docs|analyses|\.claude)/[^`*]+)`", f.read_text(encoding="utf-8")):
            assert (ROOT / path).exists(), f"{f.name} mentions missing path {path}"


def test_mentioned_route_ids_exist():
    ids = load_routes(ROOT / "data" / "routes.yaml").ids()
    for f in FILES:
        for rid in re.findall(r"`((?:eurohpc|[a-z]{2})-[a-z0-9-]+)`", f.read_text(encoding="utf-8")):
            assert rid in ids, f"{f.name} mentions unknown route id {rid}"


def test_outline_covers_route_types():
    text = (SKILL_DIR / "application-outline.md").read_text(encoding="utf-8")
    for heading in ["Playground", "Fast Lane", "Large Scale", "AI for Science", "Development and Benchmark",
                    "Regular and Extreme Scale", "National"]:
        assert f"## {heading}" in text


def test_every_route_is_mentioned():
    """A route the skill never names is a route it can never recommend."""
    text = "".join(f.read_text(encoding="utf-8") for f in FILES)
    missing = sorted(i for i in load_routes(ROOT / "data" / "routes.yaml").ids() if f"`{i}`" not in text)
    assert not missing, f"skill does not mention {missing}"


def test_every_status_and_cost_is_explained():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    missing = [v for v in get_args(Status) + get_args(Cost) if f"`{v}`" not in text]
    assert not missing, f"SKILL.md does not explain {missing}"


def test_route_ids_start_with_their_scope():
    """The skill finds the rows for a country by the id prefix."""
    for r in load_routes(ROOT / "data" / "routes.yaml").routes:
        assert r.id.split("-")[0] == ("eurohpc" if r.scope == "EU" else r.scope.lower()), r.id
