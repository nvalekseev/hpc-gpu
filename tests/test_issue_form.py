"""The error-report form on GitHub: valid shape, labels that exist, and linked from the README."""

from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
FORM = ROOT / ".github" / "ISSUE_TEMPLATE" / "route-correction.yml"


def test_form_has_what_github_requires():
    form = yaml.safe_load(FORM.read_text(encoding="utf-8"))
    assert form["name"] and form["description"]
    fields = [b for b in form["body"] if b["type"] != "markdown"]
    ids = [f["id"] for f in fields]
    assert len(ids) == len(set(ids))
    assert all(f["attributes"]["label"] for f in fields)


def test_form_asks_for_the_official_page():
    form = yaml.safe_load(FORM.read_text(encoding="utf-8"))
    required = {b["id"] for b in form["body"] if b.get("validations", {}).get("required")}
    assert {"route", "problem", "source"} <= required


def test_form_does_not_use_the_labels_the_bots_own():
    # update.yml finds its own issues by these labels
    form = yaml.safe_load(FORM.read_text(encoding="utf-8"))
    assert not {"source-change", "data-review"} & set(form["labels"])


def test_readme_links_to_the_form():
    assert f"issues/new?template={FORM.name}" in (ROOT / "README.md").read_text(encoding="utf-8")
