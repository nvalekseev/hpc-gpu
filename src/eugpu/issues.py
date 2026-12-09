"""Turn a check report into GitHub issues (create, or comment on an open one with the same title)."""

from __future__ import annotations

import json
import subprocess
import tempfile
from dataclasses import dataclass
from typing import Literal

LABEL = "source-change"
MAX_BODY_CHARS = 60_000  # GitHub's limit is 65,536
TITLES = {
    "changed": "Source changed: {id}",
    "selector-missing": "Selector missing: {id}",
    "fetch-failed": "Source unreachable: {id}",
}
FOOTER = "_Opened by the weekly page check (`.github/workflows/update.yml`)._"


@dataclass
class IssueAction:
    kind: Literal["create", "comment"]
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

    budget = MAX_BODY_CHARS - len("\n".join(head + tail)) - 100
    if len(diff) > budget:
        diff = diff[:budget] + "\n... diff truncated"
    return "\n".join(head + ["", "```diff", diff, "```"] + tail)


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


# --- runner: the only part that talks to GitHub, through the gh CLI ------------------------


def _gh(*args: str) -> str:  # pragma: no cover - needs gh and a token
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def open_source_issues() -> list[dict]:  # pragma: no cover
    out = _gh("issue", "list", "--label", LABEL, "--state", "open", "--limit", "200",
              "--json", "number,title")
    return json.loads(out)


def run_actions(actions: list[IssueAction]) -> None:  # pragma: no cover
    for action in actions:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as f:
            f.write(action.body)
            body_file = f.name
        if action.kind == "create":
            _gh("issue", "create", "--title", action.title, "--label", LABEL, "--body-file", body_file)
        else:
            _gh("issue", "comment", str(action.number), "--body-file", body_file)
        print(f"{action.kind}: {action.title}")
