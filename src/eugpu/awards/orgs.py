"""Classify organisations: a hand-kept override file first, then legal-form and name heuristics."""

from __future__ import annotations

import csv
import re
from pathlib import Path

ORG_TYPES = {"company", "startup", "sme", "university", "research-centre", "public", "unknown"}

_COMPANY = re.compile(
    r"(?:^|[\s,])(?:s\.?r\.?l\.?|s\.?p\.?a\.?|gmbh|ag|sas|sasu|sarl|s\.a\.r\.l\.|s\.?a\.?|ltd\.?|limited|inc\.?"
    r"|b\.?v\.?|n\.?v\.?|oy|oyj|ab|aps|a/s|s\.?l\.?|kft\.?|lda\.?|corporation|corp\.?|d\.o\.o\.|s\.r\.o\.?|oü|plc|llc|se|sp\. z o\.o\.|a\.?ş\.?"
    r"|anonim şirketi|società benefit)\)?$",
    re.IGNORECASE,
)
_UNIVERSITY = re.compile(
    r"universit|universid|politecnic|polytechn|hochschule|\bcollege\b|école normale|ecole normale|"
    r"scuola (?:normale|internazionale|superiore)|\buclouvain\b|[ée]cole centrale|institute of technology|\beth\b|\bepfl\b|\bkth\b",
    re.IGNORECASE,
)
_UNIVERSITY_ABBREV = re.compile(r"\b(?:TU|KU|LMU|INSA|UPC|UPM|KIT|DTU|NTNU|UCL)\b")
_RESEARCH = re.compile(
    r"consiglio nazionale|\bcnr\b|\bcnrs\b|\binria\b|\bcea\b|max[ -]planck|fraunhofer|helmholtz|"
    r"forschungszentrum|\binfn\b|istituto|institut|institute|\bcent(?:re|er|ro|rum)\b|laborator|"
    r"fondazione|foundation|supercomputing|academy of sciences|akademie|research council|"
    r"\birccs\b|osservatorio|observatory|[ée]nergie atomique|\bcineca\b|\bembl\b|\bcern\b|\becmwf\b",
    re.IGNORECASE,
)
_PUBLIC = re.compile(
    r"european commission|directorate-general|national library|"
    r"ministry|ministero|ministère|agency|agenzia|municipal|comune di|government",
    re.IGNORECASE,
)


class OrgTypesError(ValueError):
    """data/org_types.csv is invalid."""


def load_overrides(path: Path) -> dict[str, str]:
    path = Path(path)
    if not path.exists():
        return {}
    overrides = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            org, kind = row["organisation"].strip(), row["org_type"].strip()
            if kind not in ORG_TYPES:
                raise OrgTypesError(f"{path}: {org!r} has unknown org_type {kind!r}")
            overrides[org] = kind
    return overrides


def classify_org(name: str, overrides: dict[str, str]) -> str:
    name = (name or "").strip()
    if name in overrides:
        return overrides[name]
    if not name:
        return "unknown"
    if _COMPANY.search(name):
        return "company"
    if _UNIVERSITY.search(name) or _UNIVERSITY_ABBREV.search(name):
        return "university"
    if _RESEARCH.search(name):
        return "research-centre"
    if _PUBLIC.search(name):
        return "public"
    return "unknown"
