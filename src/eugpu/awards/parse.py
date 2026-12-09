"""Parse the EuroHPC awarded-projects listing, project pages and RSS feed (see docs/awards-sources.md)."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from bs4 import BeautifulSoup

BASE_URL = "https://www.eurohpc-ju.europa.eu"
LISTING_URL = BASE_URL + "/results/awarded-projects_en"
FEED_URL = BASE_URL + "/node/350/rss_en"

# Project pages and the feed spell some names differently; use the feed's spelling.
COUNTRY_NAMES = {
    "Türkiye": "Turkey",
    "Czechia": "Czech Republic",
    "UK": "United Kingdom",
    "U.K.": "United Kingdom",
    "USA": "United States",
    "United States of America": "United States",
    "The Netherlands": "Netherlands",
}

# Countries that can appear as an applicant's country: EU, EuroHPC participating states and other European
# states, plus the few non-European countries seen in the awards. Used to tell a country from an organisation.
_COUNTRY_WORDS = """
Albania Armenia Austria Belgium Bosnia-and-Herzegovina Bulgaria Croatia Cyprus Czech-Republic Denmark Estonia
Faroe-Islands Finland France Georgia Germany Greece Hungary Iceland Ireland Israel Italy Kosovo Latvia
Liechtenstein Lithuania Luxembourg Malta Moldova Montenegro Netherlands North-Macedonia Norway Poland Portugal
Romania Serbia Slovakia Slovenia Spain Sweden Switzerland Turkey Ukraine United-Kingdom
Australia Brazil Canada China India Japan Singapore South-Korea United-States
"""
COUNTRIES = frozenset(word.replace("-", " ") for word in _COUNTRY_WORDS.split())
_LINK_WORDS = {"of", "di", "de", "del", "della", "do", "da", "du", "des", "für", "in", "the", "and", "&"}


def is_country(name: str) -> bool:
    return normalize_country(name) in COUNTRIES


def split_trailing_country(text: str) -> tuple[str, str] | None:
    """'KU Leuven Belgium' -> ('KU Leuven', 'Belgium'); None when text does not end with a country."""
    words = text.split()
    for n in (3, 2, 1):
        # "Technical University of Denmark" is a name, not "Technical University of" + Denmark
        if len(words) > n and words[-n - 1].lower() not in _LINK_WORDS and is_country(" ".join(words[-n:])):
            return " ".join(words[:-n]), normalize_country(" ".join(words[-n:]))
    return None


@dataclass
class ListingItem:
    url: str
    title: str


@dataclass
class ProjectFacts:
    resources: int | None = None
    resource_unit: str | None = None
    partition: str | None = None
    allocation_period: str | None = None
    pi: str | None = None
    organisation: str | None = None
    country: str | None = None
    other_organisations: list[str] = field(default_factory=list)


@dataclass
class FeedFacts:
    access_mode: str | None = None
    call_cut_off: str | None = None
    country: str | None = None
    partition: str | None = None
    domain: str | None = None
    sectors: list[str] = field(default_factory=list)


def _text(el) -> str:
    return " ".join(el.get_text(" ").split())


def slug(url: str) -> str:
    return url.rstrip("/").rsplit("/", 1)[-1]


def parse_amount(text: str) -> int | None:
    match = re.match(r"\s*(\d[\d\s,.  ]*)", text)
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group(1))
    return int(digits) if digits else None


def normalize_unit(unit: str) -> str:
    unit = " ".join(unit.replace("-", " ").split())
    for prefix, name in (("gpu", "GPU hours"), ("node", "node hours"), ("core", "core hours")):
        if unit.lower().startswith(prefix):
            return name
    return unit


def normalize_partition(name: str) -> str:
    return re.sub(r"MareNostrum\s*5", "MareNostrum 5", " ".join(name.split()))


def normalize_country(name: str) -> str:
    name = " ".join(name.split()).strip(";.,: ")
    return COUNTRY_NAMES.get(name, name)


def parse_listing(html: bytes | str) -> tuple[list[ListingItem], int | None]:
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for block in soup.select(".ecl-content-item"):
        link = block.select_one(".ecl-content-block__title a[href]")
        if link is None:
            continue
        href = link["href"]
        url = href if href.startswith("http") else BASE_URL + href
        items.append(ListingItem(url=url, title=_text(link)))
    pages = [int(m.group(1)) for a in soup.select("a[href*='page=']")
             if (m := re.search(r"page=(\d+)", a["href"]))]
    return items, (max(pages) if pages else None)


def _split_org_line(line: str, has_pi: bool) -> tuple[str | None, str | None, str | None]:
    line = line.strip(" ;")
    if " - " in line:  # "Name, Organisation - Country"
        head, tail = line.rsplit(" - ", 1)
        if 0 < len(tail.split()) <= 3:
            line = f"{head}, {tail}"
    parts = [p.strip(" ;") for p in line.split(",")]
    parts = [p for p in parts if p]
    if not parts:
        return None, None, None

    country = None
    if is_country(parts[-1]):
        country = normalize_country(parts.pop())
    elif split := split_trailing_country(parts[-1]):
        parts[-1], country = split

    if not parts:
        return None, None, country
    if has_pi and len(parts) >= 2:
        return parts[0], ", ".join(parts[1:]), country
    return None, ", ".join(parts), country


def parse_project(html: bytes | str) -> ProjectFacts:
    soup = BeautifulSoup(html, "html.parser")
    facts = ProjectFacts()

    for block in soup.select(".ecl-fact-figures__value"):
        title = block.select_one(".ecl-fact-figures__title")
        if title is None:
            continue
        label = _text(title)
        title.extract()
        value = _text(block)
        if label.startswith("Awarded Resources"):
            facts.resources = parse_amount(value)
            unit = re.search(r"\(in ([^)]+)\)", label)
            facts.resource_unit = normalize_unit(unit.group(1)) if unit else None
        elif label == "System Partition":
            facts.partition = normalize_partition(value)
        elif label == "Allocation Period":
            facts.allocation_period = value

    for item in soup.select("details.ecl-accordion__item"):
        summary = item.find("summary")
        label = _text(summary) if summary else ""
        if not any(k in label for k in ("Investigator", "Institution", "Country")):
            continue
        lines = [_text(el) for el in item.find_all(["p", "li", "td"]) if not el.find(["p", "li", "td"])]
        if not lines:
            if summary:
                summary.extract()
            lines = [_text(item)]
        has_pi = "Investigator" in label
        entries = [part for line in lines for part in line.split(";") if part.strip()]
        parsed = [_split_org_line(entry, has_pi and i == 0) for i, entry in enumerate(entries)]
        parsed = [p for p in parsed if p[1] or p[2]]
        if parsed:
            facts.pi, facts.organisation, facts.country = parsed[0]
            facts.other_organisations = [org for _, org, _ in parsed[1:] if org]
        break
    return facts


def parse_feed(xml: bytes | str) -> dict[str, FeedFacts]:
    """Feed entries keyed by project slug (the last URL segment)."""
    root = ET.fromstring(xml)
    entries: dict[str, FeedFacts] = {}
    for item in root.findall("./channel/item"):
        link = (item.findtext("link") or "").strip()
        if not link:
            continue
        facts = FeedFacts()
        for cat in item.findall("category"):
            domain, value = cat.get("domain"), (cat.text or "").strip()
            if domain == "Access Mode":
                facts.access_mode = value
            elif domain == "Call Cut-Off":
                facts.call_cut_off = value
            elif domain == "Country":
                facts.country = normalize_country(value)
            elif domain == "System Partition":
                facts.partition = normalize_partition(value)
            elif domain == "Domain":
                facts.domain = value
            elif domain == "AI factory sectors":
                facts.sectors.append(value)
        entries[slug(link)] = facts
    return entries
