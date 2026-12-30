"""Render the routes table into the README, between markers."""

from __future__ import annotations

import re
from datetime import date

from eugpu.routes import Route, RoutesFile, display_status, next_cutoff, stale_routes

START = "<!-- routes:start -->"
END = "<!-- routes:end -->"
_STAMP = re.compile(r"<!-- built: (\d{4}-\d{2}-\d{2}) -->")

AUDIENCE_WORDS = {
    "startup": "startups",
    "sme": "SMEs",
    "industry": "industry",
    "academia": "researchers",
    "public": "public sector",
}
SCOPE_NAMES = {
    "EU": "EU-wide",
    "AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "CH": "Switzerland", "CY": "Cyprus",
    "CZ": "Czechia", "DE": "Germany", "DK": "Denmark", "EE": "Estonia", "ES": "Spain",
    "FI": "Finland", "FR": "France", "GB": "United Kingdom", "GR": "Greece", "HR": "Croatia",
    "HU": "Hungary", "IE": "Ireland", "IS": "Iceland", "IT": "Italy", "LT": "Lithuania",
    "LU": "Luxembourg", "LV": "Latvia", "NL": "Netherlands", "NO": "Norway", "PL": "Poland",
    "PT": "Portugal", "RO": "Romania", "SE": "Sweden", "SI": "Slovenia", "SK": "Slovakia",
    "TR": "Türkiye",
}
HEADER = "| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |"
RULE = "|---|---|---|---|---|---|---|"


class MarkerError(ValueError):
    """The README does not have exactly one well-ordered pair of markers."""


def _cell(text: str | None) -> str:
    if not text:
        return "—"
    return " ".join(text.split()).replace("|", "\\|")


def who_can_apply(route: Route) -> str:
    if route.eligibility:
        return route.eligibility
    if not route.audience:
        return "Not stated yet"
    words = ", ".join(AUDIENCE_WORDS[a] for a in route.audience)
    return words[0].upper() + words[1:]


def next_cutoff_cell(route: Route, today: date) -> str:
    when = next_cutoff(route, today)
    if when is None:
        never_scheduled = not route.cutoffs and route.call_closes is None
        if never_scheduled and route.status in ("open", "continuous"):
            return "Any time"
        call_ended = route.call_closes is not None and route.call_closes < today
        if route.cutoffs and not call_ended:
            # the official page lists only past dates: say so rather than suggest there are none
            return "Not yet published"
        return "—"
    if when in route.cutoffs:
        return f"{when.isoformat()} {route.cutoff_time}" if route.cutoff_time else when.isoformat()
    return f"{when.isoformat()} (call closes)"


def _row(route: Route, today: date) -> str:
    cells = [
        f"[{_cell(route.name)}]({route.url})",
        _cell(who_can_apply(route)),
        _cell(route.gpu_hours),
        _cell(route.duration),
        _cell(route.time_to_access),
        _cell(display_status(route, today)),
        _cell(next_cutoff_cell(route, today)),
    ]
    return "| " + " | ".join(cells) + " |"


def _scope_order(scope: str) -> tuple[int, str]:
    return (0, "") if scope == "EU" else (1, SCOPE_NAMES.get(scope, scope))


def render_table(rf: RoutesFile, today: date) -> str:
    lines = [f"<!-- built: {today.isoformat()} -->"]
    for scope in sorted({r.scope for r in rf.routes}, key=_scope_order):
        lines += ["", f"### {SCOPE_NAMES.get(scope, scope)}", "", HEADER, RULE]
        lines += [_row(r, today) for r in rf.routes if r.scope == scope]
    lines += [
        "",
        f"Last reviewed: {rf.last_reviewed.isoformat()}. "
        "Always confirm on the official page before applying.",
    ]
    stale = stale_routes(rf, today)
    if stale:
        names = "; ".join(r.name for r in stale)
        lines += ["", f"⚠️ These rows were not re-checked for more than 30 days, so they may be out of date: {names}."]
    return "\n".join(lines)


def _span(text: str, start: str, end: str) -> tuple[int, int]:
    if text.count(start) != 1 or text.count(end) != 1:
        raise MarkerError(f"README must contain exactly one {start} and one {end}")
    a, b = text.index(start), text.index(end)
    if b < a:
        raise MarkerError(f"{end} comes before {start}")
    return a + len(start), b


def current_block(text: str, start: str = START, end: str = END) -> str:
    a, b = _span(text, start, end)
    return text[a:b].strip("\n")


def replace_between_markers(text: str, block: str, start: str = START, end: str = END) -> str:
    a, b = _span(text, start, end)
    return text[:a] + "\n" + block + "\n" + text[b:]


def read_stamp(text: str) -> date | None:
    match = _STAMP.search(current_block(text))
    return date.fromisoformat(match.group(1)) if match else None


def _without_stamp(block: str) -> str:
    return _STAMP.sub("", block)


def update_readme(text: str, rf: RoutesFile, today: date) -> tuple[str, bool]:
    """Re-render with today's date; rewrite only if the table content changed."""
    new_block = render_table(rf, today)
    if _without_stamp(current_block(text)) == _without_stamp(new_block):
        return text, False
    return replace_between_markers(text, new_block), True


def check_readme(text: str, rf: RoutesFile) -> bool:
    """True if the README table is what the data renders on the stamped date."""
    stamp = read_stamp(text)
    if stamp is None:
        return False
    return current_block(text) == render_table(rf, stamp)
