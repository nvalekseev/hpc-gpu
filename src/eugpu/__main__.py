"""Command line: python -m eugpu {build,check}."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from eugpu import check as checker
from eugpu import issues as issuer
from eugpu.calendar import build_calendar
from eugpu.links import CAL_END, CAL_START, FEED_URL, calendar_block, subscribe_page
from eugpu.render import MarkerError, check_readme, current_block, replace_between_markers, update_readme
from eugpu.routes import RoutesError, load_routes, route_warnings
from eugpu.awards.orgs import OrgTypesError
from eugpu.sources import SourcesError, load_sources


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eugpu",
        description="EU GPU access: build the routes table and calendar, check source pages.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--root", type=Path, default=Path("."), help="repository root (default: .)")
        p.add_argument("--today", type=date.fromisoformat, default=None, help=argparse.SUPPRESS)

    build = sub.add_parser("build", help="render the README table and the cut-off calendar")
    build.add_argument("--check", action="store_true", help="exit non-zero if the README is out of date")
    common(build)

    check = sub.add_parser("check", help="compare watched pages with their saved snapshots")
    check.add_argument("--report", type=Path, help="write a JSON report to this path")
    check.add_argument("--pause", type=float, default=3.0, help=argparse.SUPPRESS)
    common(check)

    awards = sub.add_parser("awards", help="update data/awards.csv from the EuroHPC awarded projects")
    awards.add_argument("--root", type=Path, default=Path("."), help="repository root (default: .)")
    awards.add_argument("--pause", type=float, default=6.0, help="seconds between requests (default: 6)")
    awards.add_argument("--max-projects", type=int, default=None, help="fetch at most this many new projects")
    awards.add_argument("--analyse", action="store_true", help="only write analyses/*.md from data/awards.csv")
    awards.add_argument("--today", type=date.fromisoformat, default=None, help=argparse.SUPPRESS)

    issues = sub.add_parser("issues", help="open or comment on GitHub issues from a check report")
    issues.add_argument("--report", type=Path, required=True, help="JSON report written by `check`")

    review = sub.add_parser("review", help="keep one GitHub issue listing the routes data warnings")
    common(review)

    return parser


def read_text(path: Path) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def cmd_build(root: Path, today: date, check: bool) -> int:
    rf = load_routes(root / "data" / "routes.yaml")
    load_sources(root / "data" / "sources.yaml", rf.ids())
    for warning in route_warnings(rf, today):
        print(f"warning: {warning}", file=sys.stderr)

    readme_path = root / "README.md"
    readme = read_text(readme_path)
    cal_block = calendar_block(FEED_URL)
    if check:
        cal_ok = current_block(readme, CAL_START, CAL_END) == cal_block
        if not (check_readme(readme, rf) and cal_ok):
            print("README.md is out of date: run `python -m eugpu build`", file=sys.stderr)
            return 1
        print("README.md is up to date")
        return 0

    new_readme, changed = update_readme(readme, rf, today)
    if current_block(new_readme, CAL_START, CAL_END) != cal_block:
        new_readme = replace_between_markers(new_readme, cal_block, CAL_START, CAL_END)
        changed = True
    if changed:
        write_text(readme_path, new_readme)
    print(f"README.md {'updated' if changed else 'unchanged'}")

    public = root / "public"
    public.mkdir(exist_ok=True)
    (public / "cutoffs.ics").write_bytes(build_calendar(rf))
    print("public/cutoffs.ics written")
    write_text(public / "index.html", subscribe_page(FEED_URL))
    print("public/index.html written")
    return 0


def cmd_check(root: Path, report: Path | None, pause: float) -> int:
    rf = load_routes(root / "data" / "routes.yaml")
    sf = load_sources(root / "data" / "sources.yaml", rf.ids())
    results = checker.run_checks(sf.sources, checker.fetch_url, root / "data" / "snapshots", pause=pause)
    for r in results:
        detail = f" ({r.error})" if r.error else ""
        print(f"{r.outcome:17} {r.source_id}{detail}")
    if report:
        write_text(report, checker.report_json(results))
    return 0


def cmd_analyse(root: Path, today: date) -> int:
    from eugpu.awards.analyse import write_analyses
    from eugpu.awards.dataset import merge, read_rows, write_rows
    from eugpu.awards.orgs import load_aliases, load_overrides

    csv_path = root / "data" / "awards.csv"
    # Offline: re-clean rows and re-apply data/org_types.csv, so hand classifications take effect.
    overrides = load_overrides(root / "data" / "org_types.csv")
    rows = merge(read_rows(csv_path), [], {}, overrides, load_aliases(root / "data" / "org_aliases.csv"))
    write_rows(csv_path, rows)
    crawled = root / "data" / "awards_crawled.txt"
    # the date of the last crawl, so a later re-analysis does not claim fresh data
    crawled_on = date.fromisoformat(read_text(crawled).strip()) if crawled.exists() else today
    for path in write_analyses(rows, root / "analyses", crawled_on=crawled_on):
        print(f"wrote {path.relative_to(root).as_posix()}")
    return 0


def cmd_awards(root: Path, pause: float, max_projects: int | None, today: date) -> int:
    from collections import Counter

    from eugpu.awards.dataset import crawl, merge, read_rows, write_rows
    from eugpu.awards.orgs import load_aliases, load_overrides
    from eugpu.awards.parse import FEED_URL, parse_feed

    csv_path = root / "data" / "awards.csv"
    overrides = load_overrides(root / "data" / "org_types.csv")
    aliases = load_aliases(root / "data" / "org_aliases.csv")
    existing = read_rows(csv_path)
    def save(rows):  # progress survives a stop or a kill; the feed is merged at the end
        write_rows(csv_path, merge(existing, rows, {}, overrides, aliases))

    new_rows = crawl(
        checker.fetch_url, {r["url"] for r in existing}, pause=pause, max_projects=max_projects, on_batch=save
    )
    try:
        feed = parse_feed(checker.fetch_url(FEED_URL))
    except Exception as exc:  # noqa: BLE001 - the feed only enriches; the crawl still counts
        print(f"warning: could not read the feed: {exc}", file=sys.stderr)
        feed = {}
    rows = merge(existing, new_rows, feed, overrides, aliases)
    write_rows(csv_path, rows)
    write_text(root / "data" / "awards_crawled.txt", f"{today.isoformat()}\n")
    print(f"{len(new_rows)} new project(s); {len(rows)} in data/awards.csv")

    unknown = Counter(r["organisation"] for r in rows if r["org_type"] == "unknown" and r["organisation"])
    if unknown:
        print("unclassified organisations (add them to data/org_types.csv):")
        for org, count in unknown.most_common(25):
            print(f"  {count:3}  {org}")
    return 0


def cmd_issues(report: Path) -> int:
    data = json.loads(read_text(report))
    actions = issuer.issue_actions(data, issuer.open_source_issues())
    failures = issuer.run_actions(actions)
    print(f"{len(actions) - len(failures)} of {len(actions)} issue action(s) done")
    return 1 if failures else 0


def cmd_review(root: Path, today: date) -> int:
    rf = load_routes(root / "data" / "routes.yaml")
    warnings = route_warnings(rf, today)
    action = issuer.review_action(warnings, issuer.open_source_issues(issuer.REVIEW_LABEL))
    if action is None:
        print("no warnings, no open review issue")
        return 0
    failures = issuer.run_actions([action], label=issuer.REVIEW_LABEL)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles default to a legacy code page
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    today = getattr(args, "today", None) or date.today()
    try:
        if args.command == "build":
            return cmd_build(args.root, today, args.check)
        if args.command == "check":
            return cmd_check(args.root, args.report, args.pause)
        if args.command == "awards":
            if args.analyse:
                return cmd_analyse(args.root, today)
            return cmd_awards(args.root, args.pause, args.max_projects, today)
        if args.command == "issues":
            return cmd_issues(args.report)
        if args.command == "review":
            return cmd_review(args.root, today)
    except (RoutesError, SourcesError, MarkerError, OrgTypesError, issuer.GhError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
