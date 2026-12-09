"""Tables from data/awards.csv: by country, organisation type, partition; Italy in detail."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from eugpu.awards.parse import LISTING_URL

NOT_STATED = "(not stated)"
COMPANY_TYPES = ("company", "startup", "sme")


def _units(rows) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for r in rows:
        if r["resources"].isdigit() and r["resource_unit"]:
            totals[r["resource_unit"]] += int(r["resources"])
    return dict(totals)


def format_units(units: dict[str, int]) -> str:
    if not units:
        return "—"
    ordered = sorted(units.items(), key=lambda kv: (-kv[1], kv[0]))
    return "; ".join(f"{value:,} {unit}" for unit, value in ordered)


def _group(rows, key) -> list[tuple[str, int, dict[str, int]]]:
    groups: dict[str, list] = defaultdict(list)
    for r in rows:
        groups[key(r) or NOT_STATED].append(r)
    result = [(name, len(members), _units(members)) for name, members in groups.items()]
    return sorted(result, key=lambda g: (g[0] == NOT_STATED, -g[1], g[0]))


def by_country(rows):
    return _group(rows, lambda r: r["country"])


def by_org_type(rows, country: str):
    return _group([r for r in rows if r["country"] == country], lambda r: r["org_type"])


def by_partition(rows):
    return _group(rows, lambda r: r["partition"])


def top_organisations(rows, n: int = 25):
    groups: dict[str, list] = defaultdict(list)
    for r in rows:
        if r["organisation"]:
            groups[r["organisation"]].append(r)
    result = []
    for org, members in groups.items():
        country = Counter(m["country"] for m in members).most_common(1)[0][0]
        result.append((org, country, members[0]["org_type"], len(members), _units(members)))
    return sorted(result, key=lambda g: (-g[3], g[0]))[:n]


def italy_projects(rows):
    italian = [r for r in rows if r["country"] == "Italy"]
    return sorted(italian, key=lambda r: (r["org_type"] not in COMPANY_TYPES, r["organisation"], r["title"]))


# --- markdown ------------------------------------------------------------------------------


def _cell(text: str) -> str:
    return (" ".join(str(text).split()) or "—").replace("|", "\\|")


def _header(title: str, rows, crawled_on: date) -> list[str]:
    return [
        f"# {title}",
        "",
        f"Source: [EuroHPC JU awarded projects]({LISTING_URL}), crawled {crawled_on.isoformat()}, "
        f"{len(rows)} projects. Data: [`data/awards.csv`](../data/awards.csv).",
        "",
        "Coverage: peer-reviewed access modes only (Regular, Extreme Scale, AI & Data-Intensive, AI for Science, "
        "AI Large Scale). Playground, Fast Lane, Development and Benchmark awards are not published. Resources "
        "come in different units (node, core, GPU hours) and are never added across units. Organisation types "
        "come from names and a hand-kept list; `unknown` means not classified yet. Access mode is known only for "
        "awards seen in the EuroHPC feed.",
        "",
    ]


def _table(headers: list[str], body: list[list]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(_cell(c) for c in row) + " |" for row in body]
    return lines + [""]


def _grouped_table(first: str, groups) -> list[str]:
    return _table([first, "Projects", "Resources"], [[g[0], g[1], format_units(g[2])] for g in groups])


def write_analyses(rows, out_dir: Path, crawled_on: date) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    docs: dict[str, list[str]] = {}

    docs["by-country.md"] = _header("EuroHPC awards by country", rows, crawled_on) + _grouped_table(
        "Country", by_country(rows)
    )
    docs["by-partition.md"] = _header("EuroHPC awards by system partition", rows, crawled_on) + _grouped_table(
        "Partition", by_partition(rows)
    )
    top = top_organisations(rows)
    docs["top-organisations.md"] = _header("Organisations with the most EuroHPC awards", rows, crawled_on) + _table(
        ["Organisation", "Country", "Type", "Projects", "Resources"],
        [[o, c, t, n, format_units(u)] for o, c, t, n, u in top],
    )

    italian = italy_projects(rows)
    italy = _header("Who got EuroHPC hours in Italy", rows, crawled_on)
    italy += [f"{len(italian)} projects led from Italy.", "", "## By organisation type", ""]
    italy += _grouped_table("Type", by_org_type(rows, "Italy"))
    italy += ["## Projects", ""]
    italy += _table(
        ["Project", "Organisation", "Type", "Partition", "Resources", "Access mode", "Period"],
        [
            [f"[{_cell(r['title'])}]({r['url']})", r["organisation"], r["org_type"], r["partition"],
             format_units(_units([r])), r["access_mode"], r["allocation_period"]]
            for r in italian
        ],
    )
    docs["italy.md"] = italy

    paths = []
    for name, lines in docs.items():
        path = out_dir / name
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))
        paths.append(path)
    return paths
