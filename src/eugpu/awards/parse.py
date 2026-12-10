"""Parse the EuroHPC awarded-projects listing, project pages and RSS feed (see docs/awards-sources.md)."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from urllib.parse import urlparse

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


def url_key(url: str) -> str:
    """The URL path: the feed and the crawl agree on it. The last segment alone is not unique: an older
    award under /results/awarded-projects/ can share it with a newer one at the root."""
    return urlparse(url).path.rstrip("/")


_NUMBERS = re.compile(r"\s*(\d[\d\s,.;/+\u00a0\u202f]*(?:\band\b[\d\s,.;/+\u00a0\u202f]*)*)")
_AMOUNT_SEPARATOR = re.compile(r"\s*(?:;|/|\+|\band\b|,\s)\s*")


def parse_amount(text: str) -> int | None:
    """'80 000' -> 80000. A list of amounts, one per system ('500691, 3200000'), is added up:
    the page gives a single unit for all of them."""
    match = _NUMBERS.match(text)
    if not match:
        return None
    total, found = 0, False
    for part in _AMOUNT_SEPARATOR.split(match.group(1)):
        digits = re.sub(r"\D", "", part)
        if digits:
            total, found = total + int(digits), True
    return total if found else None


def normalize_unit(unit: str) -> str:
    """Name a unit by what it counts: 'GPU node hours' are node hours, 'GPU hours' are GPU hours."""
    unit = " ".join(unit.replace("-", " ").split())
    low = unit.lower()
    for word, name in (("node", "node hours"), ("core", "core hours"), ("gpu", "GPU hours")):
        if word in low:
            return name
    return unit


GPU_PARTITIONS = [
    "Leonardo Booster", "LUMI-G", "MareNostrum 5 ACC", "MeluXina GPU", "Vega GPU", "Karolina GPU",
    "Discoverer GPU", "Deucalion GPU", "JUPITER Booster", "Arrhenius GPU", "Daedalus GPU",
]
CPU_PARTITIONS = [
    "Leonardo DCGP", "LUMI-C", "MareNostrum 5 GPP", "MeluXina CPU", "Vega CPU", "Karolina CPU",
    "Discoverer CPU", "Deucalion ARM", "Deucalion x86",
]
PARTITIONS = GPU_PARTITIONS + CPU_PARTITIONS + ["MeluXina FPGA", "MeluXina", "Alice Recoque"]


def _partition_key(name: str) -> str:
    key = re.sub(r"[\s\-_]", "", name.lower())
    key = re.sub(r"^mn5", "marenostrum5", key)
    return key.replace("accc", "acc")  # a typo seen on one page


_PARTITION_BY_KEY = {_partition_key(p): p for p in PARTITIONS}


def normalize_partition(name: str) -> str:
    """One canonical spelling per system; several systems joined with ' / '."""
    parts = re.split(r"\s*(?:/|,|;|\band\b)\s*", " ".join(name.split()))
    canonical = [_PARTITION_BY_KEY.get(_partition_key(p), p) for p in parts if p]
    return " / ".join(canonical)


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


def split_org_line(line: str, has_pi: bool) -> tuple[str | None, str | None, str | None]:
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


_PERSON_WORD = re.compile(r"^(?:[A-ZÀ-Ý][\w'’.-]*|[a-z]{1,3})$")  # "Jane", "O'Neil", "J.", "van", "de"
_ORG_WORD = re.compile(r"univers|institu|cent(?:er|re|ro)|labor|\blab\b|national|school|college|academy|foundation|"
                       r"hospital|company|gmbh|s\.p\.a|ltd|inc\b|\bag\b|\bsa\b", re.IGNORECASE)


def names_a_person(entry: str) -> bool:
    parts = [p.strip() for p in entry.split(",")]
    words = parts[0].split()
    return (len(parts) >= 3 and 2 <= len(words) <= 4 and not _ORG_WORD.search(parts[0])
            and all(_PERSON_WORD.match(w) for w in words) and words[0][0].isupper())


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
        if re.match(r"(?:Awarded|Allocated|Allocation) Resources", label):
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
        # the first entry names the PI; a later "Name, Organisation, Country" names a co-PI
        parsed = [split_org_line(entry, has_pi and (i == 0 or names_a_person(entry)))
                  for i, entry in enumerate(entries)]
        parsed = [p for p in parsed if p[1] or p[2]]
        if parsed:
            facts.pi, facts.organisation, facts.country = parsed[0]
            facts.other_organisations = [org for _, org, _ in parsed[1:] if org]
        break
    return facts


def parse_feed(xml: bytes | str) -> dict[str, FeedFacts]:
    """Feed entries keyed by url_key (the project page path)."""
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
        entries[url_key(link)] = facts
    return entries
