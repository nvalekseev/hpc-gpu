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


def test_daily_update_avoids_the_top_of_the_hour():
    # GitHub delays or drops scheduled runs at minute 0, its busiest time: the 06:00 run of
    # 2026-12-10 started at 21:51, and the one of 2026-12-11 had not started by 07:19
    on = _load("update.yml")[True]  # PyYAML reads the bare key `on` as True
    for entry in on["schedule"]:
        minute = entry["cron"].split()[0]
        assert minute.isdigit() and int(minute) not in (0, 30), entry["cron"]


def _crons() -> list[str]:
    return [entry["cron"] for entry in _load("update.yml")[True]["schedule"]]


def _days(cron: str) -> set[int]:
    # day-of-week field as a set of 0..6 (0 = Sunday); supports *, lists and ranges
    field = cron.split()[4]
    if field == "*":
        return set(range(7))
    days: set[int] = set()
    for part in field.split(","):
        lo, _, hi = part.partition("-")
        days.update(range(int(lo), int(hi or lo) + 1))
    return days


def test_weekly_steps_follow_their_own_schedule_not_the_clock():
    # a Monday run delayed past midnight saw "Tuesday" and skipped the week's page check;
    # github.event.schedule names the cron that started the run, however late it starts
    steps = _load("update.yml")["jobs"]["update"]["steps"]
    text = yaml.safe_dump(steps)
    assert "date -u +%u" not in text and "steps.day" not in text
    weekly = [s for s in steps if s.get("name") in ("Check the source pages", "Add new awarded projects")]
    assert len(weekly) == 2
    for step in weekly:
        crons = [c for c in _crons() if f"github.event.schedule == '{c}'" in step["if"]]
        assert len(crons) == 1, step["if"]
        assert _days(crons[0]) == {1}  # Mondays


def test_every_day_has_one_morning_run_and_a_backup_later():
    # GitHub may drop a scheduled run; a later run the same day keeps "Next cut-off" right
    by_hour: dict[int, list[set[int]]] = {}
    for cron in _crons():
        by_hour.setdefault(int(cron.split()[1]), []).append(_days(cron))
    assert len(by_hour) == 2, _crons()
    for hour, day_sets in by_hour.items():
        covered = [d for days in day_sets for d in days]
        assert sorted(covered) == list(range(7)), (hour, day_sets)  # each day once, no double runs
    morning, backup = sorted(by_hour)
    assert backup - morning >= 6
