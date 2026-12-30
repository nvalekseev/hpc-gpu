import shutil

import pytest

from eugpu.__main__ import main
from eugpu.links import CAL_END, CAL_START
from eugpu.render import END, START


@pytest.fixture
def repo(tmp_path, fixtures_dir):
    (tmp_path / "data").mkdir()
    shutil.copy(fixtures_dir / "routes_valid.yaml", tmp_path / "data" / "routes.yaml")
    shutil.copy(fixtures_dir / "sources_valid.yaml", tmp_path / "data" / "sources.yaml")
    (tmp_path / "README.md").write_text(
        f"# T\n\n{START}\n{END}\n\n{CAL_START}\n{CAL_END}\n", encoding="utf-8", newline="\n"
    )
    return tmp_path


def build(repo, *extra, today="2026-12-09"):
    return main(["build", "--root", str(repo), "--today", today, *extra])


def test_build_writes_readme_lf_utf8(repo):
    assert build(repo) == 0
    raw = (repo / "README.md").read_bytes()
    assert b"\r" not in raw
    assert "Università".encode("utf-8") in raw


def test_check_passes_after_build_even_later(repo):
    build(repo)
    assert build(repo, "--check", today="2027-06-01") == 0


def test_check_fails_after_routes_edit(repo, capsys):
    build(repo)
    routes = repo / "data" / "routes.yaml"
    routes.write_text(routes.read_text(encoding="utf-8").replace("up to 10,000", "up to 20,000"), encoding="utf-8")
    assert build(repo, "--check") == 1
    assert "out of date" in capsys.readouterr().err


def test_build_reports_invalid_data(repo, capsys):
    (repo / "data" / "routes.yaml").write_text("last_reviewed: 2026-12-01\nroutes: []\n", encoding="utf-8")
    assert build(repo) == 1
    assert "routes.yaml" in capsys.readouterr().err


def test_build_prints_warnings(repo, capsys):
    assert build(repo, today="2027-03-01") == 0  # rows verified 2026-12-01 are now stale
    assert "warning:" in capsys.readouterr().err


def test_build_writes_calendar(repo):
    assert build(repo) == 0
    ics = (repo / "public" / "cutoffs.ics").read_bytes()
    assert ics.startswith(b"BEGIN:VCALENDAR\r\n")
    assert b"\r\r\n" not in ics


def test_build_writes_subscribe_page(repo):
    assert build(repo) == 0
    raw = (repo / "public" / "index.html").read_bytes()
    assert b"webcal://" in raw and b"\r" not in raw


def test_check_does_not_write_calendar(repo):
    build(repo)
    (repo / "public" / "cutoffs.ics").unlink()
    assert build(repo, "--check") == 0
    assert not (repo / "public" / "cutoffs.ics").exists()


def test_build_writes_calendar_links(repo):
    build(repo)
    assert "calendar.google.com" in (repo / "README.md").read_text(encoding="utf-8")


def test_check_fails_when_calendar_links_edited(repo):
    build(repo)
    readme = repo / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8").replace("calendar.google.com", "calendar.example.com"), encoding="utf-8")
    assert build(repo, "--check") == 1


def test_check_command_writes_report_and_snapshots(repo, monkeypatch, fixtures_dir):
    import json

    from eugpu import check as checker

    html = (fixtures_dir / "pages" / "original.html").read_bytes()
    monkeypatch.setattr(checker, "fetch_url", lambda url: html)
    report = repo / "report.json"
    assert main(["check", "--root", str(repo), "--report", str(report), "--pause", "0"]) == 0
    results = json.loads(report.read_text(encoding="utf-8"))["results"]
    assert {r["source_id"] for r in results} == {"test-eu-page", "test-it-page"}
    # fixture selectors ("main article", "#content") do not exist in the page
    assert {r["outcome"] for r in results} == {"selector-missing"}


def test_issues_command_uses_report(tmp_path, monkeypatch):
    import json

    from eugpu import issues as issuer

    report = tmp_path / "report.json"
    report.write_text(json.dumps({"results": [
        {"source_id": "a", "url": "https://example.org/a", "outcome": "changed",
         "routes": ["r"], "diff": "-x\n+y", "error": None},
        {"source_id": "b", "url": "https://example.org/b", "outcome": "unchanged",
         "routes": ["r"], "diff": None, "error": None},
    ]}), encoding="utf-8")
    done = []
    monkeypatch.setattr(issuer, "open_source_issues", lambda: [{"number": 3, "title": "Source changed: a"}])
    monkeypatch.setattr(issuer, "run_actions", lambda actions: done.extend(actions) or [])
    assert main(["issues", "--report", str(report)]) == 0
    assert [(a.kind, a.number) for a in done] == [("comment", 3)]


def test_issues_command_fails_when_gh_fails(tmp_path, monkeypatch):
    import json

    from eugpu import issues as issuer

    report = tmp_path / "report.json"
    report.write_text(json.dumps({"results": [
        {"source_id": "a", "url": "https://example.org/a", "outcome": "changed",
         "routes": ["r"], "diff": "-x\n+y", "error": None}]}), encoding="utf-8")
    monkeypatch.setattr(issuer, "open_source_issues", lambda: [])
    monkeypatch.setattr(issuer, "run_actions", lambda actions: ["gh issue create: HTTP 401"])
    assert main(["issues", "--report", str(report)]) == 1


def test_issues_command_reports_gh_list_failure(tmp_path, monkeypatch, capsys):
    import json

    from eugpu import issues as issuer

    report = tmp_path / "report.json"
    report.write_text(json.dumps({"results": []}), encoding="utf-8")

    def broken():
        raise issuer.GhError("gh issue list: HTTP 401: Bad credentials")

    monkeypatch.setattr(issuer, "open_source_issues", broken)
    assert main(["issues", "--report", str(report)]) == 1
    assert "Bad credentials" in capsys.readouterr().err


def test_awards_command_builds_csv(tmp_path, monkeypatch, fixtures_dir, capsys):
    from eugpu import check as checker
    from eugpu.awards.dataset import read_rows
    from eugpu.awards.parse import FEED_URL
    from test_awards_dataset import fake_site

    site = fake_site()
    feed = (fixtures_dir / "awards" / "feed.xml").read_bytes()
    monkeypatch.setattr(checker, "fetch_url", lambda url: feed if url == FEED_URL else site(url))
    (tmp_path / "data").mkdir()
    assert main(["awards", "--root", str(tmp_path), "--pause", "0"]) == 0
    rows = read_rows(tmp_path / "data" / "awards.csv")
    assert len(rows) == 3
    out = capsys.readouterr().out
    assert "3 new project(s)" in out
    assert "New Mind AI" in out  # listed as unclassified

    # second run: nothing new to fetch
    assert main(["awards", "--root", str(tmp_path), "--pause", "0"]) == 0
    assert "0 new project(s)" in capsys.readouterr().out


def test_awards_command_survives_feed_failure(tmp_path, monkeypatch, capsys):
    from eugpu import check as checker
    from eugpu.awards.parse import FEED_URL
    from test_awards_dataset import fake_site

    site = fake_site()

    def fetch(url):
        if url == FEED_URL:
            raise OSError("feed down")
        return site(url)

    monkeypatch.setattr(checker, "fetch_url", fetch)
    (tmp_path / "data").mkdir()
    assert main(["awards", "--root", str(tmp_path), "--pause", "0"]) == 0
    assert "feed down" in capsys.readouterr().err


def test_awards_analyse_is_offline(tmp_path, monkeypatch):
    from eugpu import check as checker
    from eugpu.awards.dataset import COLUMNS, write_rows

    def no_network(url):
        raise AssertionError("analyse must not fetch")

    monkeypatch.setattr(checker, "fetch_url", no_network)
    (tmp_path / "data").mkdir()
    row = dict.fromkeys(COLUMNS, "")
    row.update(url="https://x/1", title="T", country="Italy", organisation="Domyn S.p.A.", org_type="company")
    write_rows(tmp_path / "data" / "awards.csv", [row])
    (tmp_path / "data" / "awards_crawled.txt").write_text("2026-12-01\n", encoding="utf-8")
    assert main(["awards", "--root", str(tmp_path), "--analyse", "--today", "2026-12-09"]) == 0
    italy = (tmp_path / "analyses" / "italy.md").read_text(encoding="utf-8")
    assert "crawled 2026-12-01" in italy and "Domyn S.p.A." in italy  # the crawl date, not today


def test_awards_command_records_crawl_date(tmp_path, monkeypatch):
    from eugpu import check as checker
    from test_awards_dataset import fake_site

    monkeypatch.setattr(checker, "fetch_url", fake_site())
    (tmp_path / "data").mkdir()
    assert main(["awards", "--root", str(tmp_path), "--pause", "0", "--today", "2026-12-09"]) == 0
    raw = (tmp_path / "data" / "awards_crawled.txt").read_bytes()
    assert raw == b"2026-12-09\n"


def test_awards_analyse_reapplies_org_types(tmp_path, monkeypatch):
    from eugpu import check as checker
    from eugpu.awards.dataset import COLUMNS, read_rows, write_rows

    monkeypatch.setattr(checker, "fetch_url", lambda url: (_ for _ in ()).throw(AssertionError("no fetch")))
    (tmp_path / "data").mkdir()
    row = dict.fromkeys(COLUMNS, "")
    row.update(url="https://x/1", title="T", country="Italy;", organisation="Domyn", org_type="unknown")
    write_rows(tmp_path / "data" / "awards.csv", [row])
    (tmp_path / "data" / "org_types.csv").write_text("organisation,org_type\nDomyn,company\n", encoding="utf-8")
    assert main(["awards", "--root", str(tmp_path), "--analyse", "--today", "2026-12-09"]) == 0
    [saved] = read_rows(tmp_path / "data" / "awards.csv")
    assert (saved["org_type"], saved["country"]) == ("company", "Italy")
    assert "| company | 1 |" in (tmp_path / "analyses" / "italy.md").read_text(encoding="utf-8")


def test_review_command_creates_issue_for_stale_data(repo, monkeypatch):
    from eugpu import issues as issuer

    done = []
    monkeypatch.setattr(issuer, "open_source_issues", lambda label: [])
    monkeypatch.setattr(issuer, "run_actions", lambda actions, label: done.extend(actions) or [])
    assert main(["review", "--root", str(repo), "--today", "2027-03-01"]) == 0
    assert [a.kind for a in done] == ["create"]
    assert "more than 30 days ago" in done[0].body


def test_review_command_quiet_when_nothing_to_do(repo, monkeypatch):
    from eugpu import issues as issuer

    monkeypatch.setattr(issuer, "open_source_issues", lambda label: [])
    assert main(["review", "--root", str(repo), "--today", "2026-12-09"]) == 0


def test_review_command_fails_when_gh_fails(repo, monkeypatch):
    from eugpu import issues as issuer

    monkeypatch.setattr(issuer, "open_source_issues", lambda label: [])
    monkeypatch.setattr(issuer, "run_actions", lambda actions, label: ["gh issue create: HTTP 401"])
    assert main(["review", "--root", str(repo), "--today", "2027-03-01"]) == 1
