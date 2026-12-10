"""Workflow shapes that past failures taught us to keep."""

from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).parent.parent / ".github" / "workflows"


def _load(name: str) -> dict:
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


def test_pages_builds_and_deploys_in_separate_jobs():
    # deploy-pages looked up the artifact half a second after it was uploaded in the same job and,
    # on push runs, found none ("No artifacts named github-pages"); a separate job starts later
    jobs = _load("pages.yml")["jobs"]
    build_steps = [s.get("uses", "") for s in jobs["build"]["steps"]]
    deploy_steps = [s.get("uses", "") for s in jobs["deploy"]["steps"]]
    assert any(u.startswith("actions/upload-pages-artifact@") for u in build_steps)
    assert not any(u.startswith("actions/deploy-pages@") for u in build_steps)
    assert jobs["deploy"]["needs"] == "build"


def test_pages_deploy_retries_once():
    steps = _load("pages.yml")["jobs"]["deploy"]["steps"]
    deploys = [s for s in steps if s.get("uses", "").startswith("actions/deploy-pages@")]
    assert len(deploys) == 2
    first, retry = deploys
    assert first.get("continue-on-error") is True
    assert retry["if"] == f"steps.{first['id']}.outcome == 'failure'"
