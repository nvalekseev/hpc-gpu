"""Build data/awards.csv: crawl new projects, merge with the existing file, fill fields from the feed."""

from __future__ import annotations

import csv
import re
import sys
import time
from pathlib import Path
from typing import Callable

from eugpu.awards.orgs import classify_org
from eugpu.awards.parse import (
    LISTING_URL,
    FeedFacts,
    is_country,
    names_a_person,
    normalize_country,
    normalize_partition,
    normalize_unit,
    parse_listing,
    parse_project,
    split_org_line,
    url_key,
    split_trailing_country,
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
    on_batch: Callable[[list[dict[str, str]]], None] | None = None,
    batch_size: int = 25,
    cooldown: float = 120.0,
) -> list[dict[str, str]]:
    """Visit the listing pages; fetch only project pages not already known.

    Polite and resumable: a page that fails is retried once after `cooldown` seconds, then skipped;
    `max_failures` failed pages in a row end that phase (listing pages found so far are still used),
    and `max_projects` caps one run. `on_batch(rows)` is called every `batch_size` new rows and at the
    end, so callers can save progress; the next run continues where this one stopped.
    """

    def wait(seconds: float) -> None:
        if seconds:
            time.sleep(seconds)

    def warn(message: str) -> None:
        print(f"warning: {message}", file=sys.stderr)

    def get(url: str) -> bytes:
        try:
            return fetch(url)
        except Exception as exc:  # noqa: BLE001 - usually HTTP 429 after fetch_with_retry gave up
            warn(f"{url} failed ({exc}); retrying once in {cooldown:.0f} s")
            wait(cooldown)
            return fetch(url)

    items, last_page = parse_listing(fetch(f"{LISTING_URL}?page=0"))
    failures = 0
    for number in range(1, (last_page or 0) + 1):
        wait(pause)
        url = f"{LISTING_URL}?page={number}"
        try:
            more, _ = parse_listing(get(url))
            failures = 0
        except Exception as exc:  # noqa: BLE001
            warn(f"skipped listing {url}: {exc}")
            failures += 1
            if failures >= max_failures:
                warn(f"{failures} listing pages failed in a row, stopping with {len(items)} projects found")
                break
            continue
        items += more

    rows: list[dict[str, str]] = []
    failures = 0
    for item in items:
        if item.url in known_urls:
            continue
        if max_projects is not None and len(rows) >= max_projects:
            break
        wait(pause)
        try:
            rows.append(_project_row(item.url, item.title, get(item.url)))
            if on_batch and len(rows) % batch_size == 0:
                on_batch(rows)
            failures = 0
        except Exception as exc:  # noqa: BLE001 - one bad page must not stop the crawl
            warn(f"skipped {item.url}: {exc}")
            failures += 1
            if failures >= max_failures:
                warn(f"{failures} failures in a row, stopping; run again later to continue")
                break
        known_urls = known_urls | {item.url}
    if on_batch and rows and len(rows) % batch_size:
        on_batch(rows)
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
    if not row["country"] and " - " in row["organisation"]:
        head, tail = row["organisation"].rsplit(" - ", 1)
        if is_country(tail):
            row["organisation"], row["country"] = head.strip(), normalize_country(tail)
    if not row["country"] and is_country(row["organisation"]):
        row["organisation"], row["country"] = "", normalize_country(row["organisation"])
    if row["country"] and not is_country(row["country"]):
        # an earlier parser read "PI, Organisation Country" as "Organisation, Country". Repair only when a
        # known country can be split off; an unknown country is left for tests/test_data.py to flag.
        split = split_trailing_country(row["country"])
        if split:
            if not row["pi"]:
                row["pi"] = row["organisation"]
            row["organisation"], row["country"] = split
    if ";" in row["organisation"]:
        # several institutions in one cell: the first leads, the rest join other_organisations
        entries = [e for e in (split_org_line(part, False) for part in row["organisation"].split(";")) if e[1]]
        if entries:
            _, organisation, country = entries[0]
            row["organisation"] = organisation
            row["country"] = country or row["country"]
            extra = [org for _, org, _ in entries[1:]]
            row["other_organisations"] = "; ".join(extra + [row["other_organisations"]])
    if row["country"] and row["organisation"].endswith(", " + row["country"]):
        row["organisation"] = row["organisation"][: -len(", " + row["country"])]
    if row["resource_unit"]:
        row["resource_unit"] = normalize_unit(row["resource_unit"])
    if row["partition"]:
        row["partition"] = normalize_partition(row["partition"])
    others = [o.strip() for o in row["other_organisations"].split(";")]
    # "Name, Organisation": a co-PI read as a partner by an earlier parser
    others = [o.split(",", 1)[1].strip() if "," in o and names_a_person(o + ", -") else o for o in others]
    row["other_organisations"] = "; ".join(o for o in others if o)
    return row


def merge(
    existing: list[dict[str, str]],
    new_rows: list[dict[str, str]],
    feed: dict[str, FeedFacts],
    overrides: dict[str, str],
    aliases: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    by_url = {r["url"]: {**_blank(), **r} for r in existing}
    for row in new_rows:
        by_url.setdefault(row["url"], {**_blank(), **row})

    for row in by_url.values():
        clean_row(row)
        if aliases:
            row["organisation"] = aliases.get(row["organisation"], row["organisation"])
            others = [aliases.get(o, o) for o in row["other_organisations"].split("; ") if o]
            row["other_organisations"] = "; ".join(others)
        facts = feed.get(url_key(row["url"]))
        if facts:
            for name in FEED_FIELDS:
                value = getattr(facts, name)
                if value and not row[name]:
                    row[name] = value
            if facts.sectors and not row["sectors"]:
                row["sectors"] = "; ".join(facts.sectors)
        row["org_type"] = classify_org(row["organisation"], overrides)
    return sorted(_drop_duplicates(by_url.values()), key=lambda r: r["url"])


def _award_key(row: dict[str, str]) -> tuple[str, ...]:
    title = re.sub(r"[^a-z0-9]", "", row["title"].lower())
    return (title, row["partition"], row["resources"], row["resource_unit"], row["pi"])


def _drop_duplicates(rows) -> list[dict[str, str]]:
    """The site sometimes publishes one award twice ('<slug>_en' and '<slug>-0_en'). Keep the fuller row,
    then the shorter URL. Same title with a different system, amount or PI is a different award."""
    def rank(row: dict[str, str]) -> tuple:
        return (-sum(bool(v) for v in row.values()), len(row["url"]), row["url"])

    best: dict[tuple[str, ...], dict[str, str]] = {}
    for row in rows:
        key = _award_key(row) if row["title"] else (row["url"],)
        if key not in best or rank(row) < rank(best[key]):
            best[key] = row
    return list(best.values())
