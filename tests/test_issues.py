import pytest

from eugpu.issues import MAX_BODY_CHARS, IssueAction, issue_actions, issue_body


def result(outcome, source_id="eurohpc-aif-fast-lane", diff=None, error=None):
    return {
        "source_id": source_id,
        "url": f"https://example.org/{source_id}",
        "outcome": outcome,
        "routes": ["eurohpc-aif-fast-lane"],
        "diff": diff,
        "error": error,
    }


def report(*results):
    return {"results": list(results)}


DIFF = "--- a (saved)\n+++ a (now)\n@@ -1 +1 @@\n-Call status: Open\n+Call status: Closed"


def test_changed_opens_issue():
    actions = issue_actions(report(result("changed", diff=DIFF)), open_issues=[])
    assert actions == [
        IssueAction(kind="create", title="Source changed: eurohpc-aif-fast-lane", body=actions[0].body)
    ]
    body = actions[0].body
    assert "https://example.org/eurohpc-aif-fast-lane" in body
    assert "`eurohpc-aif-fast-lane`" in body
    assert "```diff\n" + DIFF + "\n```" in body


def test_comment_when_same_title_open():
    open_issues = [
        {"number": 7, "title": "Source changed: eurohpc-aif-fast-lane"},
        {"number": 9, "title": "Source changed: eurohpc-aif-fast-lane-extra"},
    ]
    actions = issue_actions(report(result("changed", diff=DIFF)), open_issues)
    assert len(actions) == 1
    assert actions[0].kind == "comment"
    assert actions[0].number == 7


@pytest.mark.parametrize(
    "outcome, title",
    [
        ("selector-missing", "Selector missing: eurohpc-aif-fast-lane"),
        ("fetch-failed", "Source unreachable: eurohpc-aif-fast-lane"),
    ],
)
def test_problem_outcomes_open_issues(outcome, title):
    actions = issue_actions(report(result(outcome, error="HTTP Error 503")), [])
    assert [a.title for a in actions] == [title]
    assert "HTTP Error 503" in actions[0].body


@pytest.mark.parametrize("outcome", ["unchanged", "new"])
def test_quiet_outcomes(outcome):
    assert issue_actions(report(result(outcome)), []) == []


def test_body_stays_under_github_limit():
    body = issue_body(result("changed", diff="+" + "x" * 100_000))
    assert len(body) <= MAX_BODY_CHARS < 65_536
    assert body.rstrip().endswith("```") or "truncated" in body


def test_several_results():
    actions = issue_actions(
        report(
            result("changed", source_id="a", diff=DIFF),
            result("unchanged", source_id="b"),
            result("fetch-failed", source_id="c", error="timeout"),
        ),
        [],
    )
    assert [a.title for a in actions] == ["Source changed: a", "Source unreachable: c"]
