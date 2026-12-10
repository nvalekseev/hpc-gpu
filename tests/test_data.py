"""The real data files must always load and hang together."""

from pathlib import Path

from eugpu.render import SCOPE_NAMES
from eugpu.routes import load_routes
from eugpu.sources import load_sources

DATA = Path(__file__).parent.parent / "data"


def test_routes_and_sources_load():
    rf = load_routes(DATA / "routes.yaml")
    sf = load_sources(DATA / "sources.yaml", rf.ids())
    assert rf.routes
    assert sf.sources


def test_every_route_has_url():
    rf = load_routes(DATA / "routes.yaml")
    assert all(r.url.startswith("https://") for r in rf.routes)


def test_every_route_is_watched():
    rf = load_routes(DATA / "routes.yaml")
    sf = load_sources(DATA / "sources.yaml", rf.ids())
    assert rf.ids() - sf.covered_route_ids() == set()


def test_every_scope_has_a_heading_name():
    # the README groups routes by country; a code without a name would show as a bare "LT"
    rf = load_routes(DATA / "routes.yaml")
    assert {r.scope for r in rf.routes} - SCOPE_NAMES.keys() == set()


def test_no_placeholder_cutoff_years():
    # EuroHPC pages list 31 Dec 2033 as a formal call end; it must never be entered as a cut-off.
    rf = load_routes(DATA / "routes.yaml")
    assert all(c.year < 2030 for r in rf.routes for c in r.cutoffs)


def test_awards_csv_countries_are_known():
    from eugpu.awards.dataset import read_rows
    from eugpu.awards.parse import is_country

    # clean_row leaves an unrecognised country in place (it never overwrites the organisation with it);
    # this test is where it surfaces: add the spelling to COUNTRY_NAMES in eugpu/awards/parse.py
    rows = read_rows(DATA / "awards.csv")
    bad = sorted({r["country"] for r in rows if r["country"] and not is_country(r["country"])})
    assert bad == [], f"unknown country names, add them to COUNTRY_NAMES: {bad}"


def test_awards_csv_has_no_duplicate_awards():
    from eugpu.awards.dataset import _award_key, read_rows

    rows = read_rows(DATA / "awards.csv")
    keys = [_award_key(r) for r in rows if r["title"]]
    assert len(keys) == len(set(keys))


def test_awards_amounts_are_plausible():
    """A joined-up list of amounts once produced 5,006,913,200,000 node hours."""
    from eugpu.awards.dataset import read_rows

    rows = read_rows(DATA / "awards.csv")
    assert all(int(r["resources"]) < 10**9 for r in rows if r["resources"])


def test_org_types_csv_loads():
    from eugpu.awards.orgs import load_overrides

    assert load_overrides(DATA / "org_types.csv")
