"""Build data/awards.csv: crawl new projects, merge with the existing file, fill fields from the feed."""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path
from typing import Callable

from eugpu.awards.orgs import classify_org
from eugpu.awards.parse import (
    LISTING_URL,
    FeedFacts,
    normalize_country,
    normalize_unit,
    parse_listing,
    parse_project,
    slug,
)

COLUMNS = [
    "url", "title", "access_mode", "call_cut_off", "allocation_period", "partition",
    "resources", "resource_unit", "pi", "organisation", "other_organisations", "country",
    "org_type", "domain", "sectors",
]
FEED_FIELDS = ["access_mode", "call_cut_off", "domain", "country", "partition"]

Fetch = Callable[[str], bytes]


def _blank() -> dict[str, str]:
    return dict.fromkeys(COLUMNS, "")


def read_rows(path: Path) -> list[dict[str, str]]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return [{c: row.get(c, "") or "" for c in COLUMNS} for row in csv.DictReader(f)]


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["url"]))


def _project_row(url: str, title: str, html: bytes) -> dict[str, str]:
    facts = parse_project(html)
    row = _blank()
    row.update(
        url=url,
        title=title,
        allocation_period=facts.allocation_period or "",
        partition=facts.partition or "",
        resources="" if facts.resources is None else str(facts.resources),
        resource_unit=facts.resource_unit or "",
        pi=facts.pi or "",
        organisation=facts.organisation or "",
        other_organisations="; ".join(facts.other_organisations),
        country=facts.country or "",
    )
    return row


def crawl(
    fetch: Fetch,
    known_urls: set[str],
    pause: float = 6.0,
    max_projects: int | None = None,
    max_failures: int = 3,
) -> list[dict[str, str]]:
    """Visit the listing pages; fetch only project pages not already known.

    Polite and resumable: a failed listing page ends pagination (items found so far are kept),
    `max_failures` project failures in a row end the crawl, and `max_projects` caps one run.
    Callers save what is returned, so the next run continues where this one stopped.
    """

    def wait() -> None:
        if pause:
            time.sleep(pause)

    def warn(message: str) -> None:
        print(f"warning: {message}", file=sys.stderr)

    items, last_page = parse_listing(fetch(f"{LISTING_URL}?page=0"))
    for number in range(1, (last_page or 0) + 1):
        wait()
        url = f"{LISTING_URL}?page={number}"
        try:
            more, _ = parse_listing(fetch(url))
        except Exception as exc:  # noqa: BLE001
            warn(f"listing {url} failed ({exc}); continuing with {len(items)} projects found so far")
            break
        items += more

    rows: list[dict[str, str]] = []
    failures = 0
    for item in items:
        if item.url in known_urls:
            continue
        if max_projects is not None and len(rows) >= max_projects:
            break
        wait()
        try:
            rows.append(_project_row(item.url, item.title, fetch(item.url)))
            failures = 0
        except Exception as exc:  # noqa: BLE001 - one bad page must not stop the crawl
            warn(f"skipped {item.url}: {exc}")
            failures += 1
            if failures >= max_failures:
                warn(f"{failures} failures in a row, stopping; run again later to continue")
                break
        known_urls = known_urls | {item.url}
    return rows


def clean_row(row: dict[str, str]) -> dict[str, str]:
    """Repair rows parsed by earlier versions; idempotent."""
    if " - " in row["country"]:
        organisation, country = row["country"].rsplit(" - ", 1)
        if not row["pi"]:
            row["pi"] = row["organisation"]
        row["organisation"], row["country"] = organisation.strip(), country
    row["country"] = normalize_country(row["country"])
    row["organisation"] = row["organisation"].strip(" ;")
    if row["resource_unit"]:
        row["resource_unit"] = normalize_unit(row["resource_unit"])
    others = [o.strip() for o in row["other_organisations"].split(";")]
    row["other_organisations"] = "; ".join(o for o in others if o)
    return row


def merge(
    existing: list[dict[str, str]],
    new_rows: list[dict[str, str]],
    feed: dict[str, FeedFacts],
    overrides: dict[str, str],
) -> list[dict[str, str]]:
    by_url = {r["url"]: {**_blank(), **r} for r in existing}
    for row in new_rows:
        by_url.setdefault(row["url"], {**_blank(), **row})

    for row in by_url.values():
        clean_row(row)
        facts = feed.get(slug(row["url"]))
        if facts:
            for name in FEED_FIELDS:
                value = getattr(facts, name)
                if value and not row[name]:
                    row[name] = value
            if facts.sectors and not row["sectors"]:
                row["sectors"] = "; ".join(facts.sectors)
        row["org_type"] = classify_org(row["organisation"], overrides)
    return sorted(by_url.values(), key=lambda r: r["url"])
