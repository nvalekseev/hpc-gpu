"""Turn a check report into GitHub issues (create, or comment on an open one with the same title)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from typing import Callable, Literal

LABEL = "source-change"
MAX_BODY_CHARS = 60_000  # GitHub's limit is 65,536
TITLES = {
    "changed": "Source changed: {id}",
    "selector-missing": "Selector missing: {id}",
    "fetch-failed": "Source unreachable: {id}",
}
FOOTER = "_Opened by the weekly page check (`.github/workflows/update.yml`)._"
REVIEW_LABEL = "data-review"
REVIEW_TITLE = "Routes need a review"


@dataclass
class IssueAction:
    kind: Literal["create", "comment", "edit", "close"]
    title: str
    body: str
    number: int | None = None


def issue_body(result: dict) -> str:
    routes = ", ".join(f"`{r}`" for r in result["routes"])
    head = [
        f"**Page:** {result['url']}",
        f"**Routes:** {routes}",
        "",
    ]
    outcome = result["outcome"]
    if outcome == "changed":
        head.append(
            "The watched part of this page changed. If a fact in the table changed, update "
            "`data/routes.yaml` (and the row's `verified` date), then close this issue."
        )
    elif outcome == "selector-missing":
        head.append(
            "The CSS selector in `data/sources.yaml` no longer matches: the page layout probably "
            "changed. Fix the selector; the next run saves a new snapshot."
        )
    else:
        head.append("The page could not be fetched. If this repeats, check whether the URL moved.")
    if result.get("error"):
        head += ["", f"Error: `{result['error']}`"]

    tail = ["", FOOTER]
    diff = result.get("diff")
    if not diff:
        return "\n".join(head + tail)

    # a fence longer than any run of backticks on the page, so page text cannot close the block
    fence = "`" * max(3, max((len(run) for run in re.findall(r"`+", diff)), default=0) + 1)
    budget = MAX_BODY_CHARS - len("\n".join(head + tail)) - 100
    if len(diff) > budget:
        cut = diff.rfind("\n", 0, budget)
        diff = diff[: cut if cut > 0 else budget] + "\n... diff truncated"
    return "\n".join(head + ["", f"{fence}diff", diff, fence] + tail)


def issue_actions(report: dict, open_issues: list[dict]) -> list[IssueAction]:
    by_title = {issue["title"]: issue["number"] for issue in open_issues}
    actions = []
    for result in report["results"]:
        template = TITLES.get(result["outcome"])
        if template is None:
            continue
        title = template.format(id=result["source_id"])
        body = issue_body(result)
        if title in by_title:
            actions.append(IssueAction("comment", title, body, by_title[title]))
        else:
            actions.append(IssueAction("create", title, body))
    return actions


def review_action(warnings: list[str], open_issues: list[dict]) -> IssueAction | None:
    """One standing issue for data warnings: created, kept current by editing (not a daily comment),
    closed when the warnings are gone."""
    number = next((i["number"] for i in open_issues if i["title"] == REVIEW_TITLE), None)
    if not warnings:
        return IssueAction("close", REVIEW_TITLE, "All warnings are resolved.", number) if number else None
    body = "\n".join(
        ["The daily build found rows in `data/routes.yaml` that need a look:", ""]
        + [f"- {w}" for w in warnings]
        + ["", "Check each official page, update the row and its `verified` date, then run `python -m eugpu build`.",
           "This issue updates itself every day and closes when the list is empty.", "",
           "_Kept by the daily build (`.github/workflows/update.yml`)._"]
    )
    if number:
        return IssueAction("edit", REVIEW_TITLE, body, number)
    return IssueAction("create", REVIEW_TITLE, body)


# --- runner: the only part that talks to GitHub, through the gh CLI ------------------------


class GhError(RuntimeError):
    """A gh command failed; the message carries gh's own error output."""


def _gh(*args: str) -> str:  # pragma: no cover - needs gh and a token
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise GhError(f"gh {' '.join(args[:2])}: {(done.stderr or done.stdout).strip()}")
    return done.stdout


def open_source_issues(label: str = LABEL) -> list[dict]:  # pragma: no cover
    out = _gh("issue", "list", "--label", label, "--state", "open", "--limit", "200",
              "--json", "number,title")
    return json.loads(out)


def run_actions(actions: list[IssueAction], gh: Callable[..., str] = _gh, label: str = LABEL) -> list[str]:
    """Run every action even if one fails; return the error messages."""
    failures = []
    for action in actions:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as f:
            f.write(action.body)
            body_file = f.name
        try:
            if action.kind == "create":
                gh("issue", "create", "--title", action.title, "--label", label, "--body-file", body_file)
            elif action.kind == "edit":
                gh("issue", "edit", str(action.number), "--body-file", body_file)
            elif action.kind == "close":
                gh("issue", "close", str(action.number), "--comment", action.body)
            else:
                gh("issue", "comment", str(action.number), "--body-file", body_file)
            print(f"{action.kind}: {action.title}")
        except GhError as exc:
            failures.append(str(exc))
            print(f"failed: {action.title}: {exc}", file=sys.stderr)
        finally:
            os.remove(body_file)
    return failures
