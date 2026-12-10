import pytest

from eugpu.issues import FOOTER, MAX_BODY_CHARS, IssueAction, issue_actions, issue_body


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
    assert "diff truncated" in body
    assert body.rstrip().endswith(FOOTER)
    fence = "\n```\n"
    assert fence in body[body.index("diff truncated"):]  # the code block is closed after truncation


def test_truncation_cuts_at_a_line_end():
    diff = "\n".join("+" + "y" * 99 for _ in range(1000))
    body = issue_body(result("changed", diff=diff))
    kept = body.split("```diff\n", 1)[1].split("\n... diff truncated", 1)[0]
    assert all(len(line) == 100 for line in kept.split("\n"))


def test_backticks_in_the_page_do_not_close_the_block():
    body = issue_body(result("changed", diff="-old\n+use ```code``` here"))
    assert "````diff" in body and body.count("````") == 2


def test_run_actions_reports_gh_errors_and_keeps_going(tmp_path):
    from eugpu.issues import GhError, run_actions

    calls = []

    def gh(*args):
        calls.append(args)
        if args[1] == "create":
            raise GhError("gh issue create: HTTP 401: Bad credentials")
        return ""

    actions = [IssueAction("create", "Source changed: a", "body"), IssueAction("comment", "Source changed: b", "body", 7)]
    failures = run_actions(actions, gh=gh)
    assert len(calls) == 2
    assert failures == ["gh issue create: HTTP 401: Bad credentials"]
    body_files = [a[a.index("--body-file") + 1] for a in calls]
    assert not any(__import__("os").path.exists(f) for f in body_files)  # temp files removed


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


def test_review_issue_created_from_warnings():
    from eugpu.issues import REVIEW_TITLE, review_action

    action = review_action(["a: last verified 2026-10-01, more than 30 days ago"], open_issues=[])
    assert (action.kind, action.title) == ("create", REVIEW_TITLE)
    assert "- a: last verified 2026-10-01" in action.body


def test_review_issue_edited_not_commented_daily():
    from eugpu.issues import REVIEW_TITLE, review_action

    action = review_action(["a: stale"], open_issues=[{"number": 9, "title": REVIEW_TITLE}])
    assert (action.kind, action.number) == ("edit", 9)


def test_review_issue_closed_when_all_clear():
    from eugpu.issues import REVIEW_TITLE, review_action

    action = review_action([], open_issues=[{"number": 9, "title": REVIEW_TITLE}])
    assert (action.kind, action.number) == ("close", 9)
    assert review_action([], open_issues=[]) is None


def test_run_actions_edit_and_close():
    from eugpu.issues import run_actions

    calls = []
    run_actions([IssueAction("edit", "t", "body", 9), IssueAction("close", "t", "All clear.", 9)],
                gh=lambda *a: calls.append(a) or "")
    assert calls[0][:3] == ("issue", "edit", "9") and "--body-file" in calls[0]
    assert calls[1][:3] == ("issue", "close", "9") and "--comment" in calls[1]
