"""The real data files must always load and hang together."""

from pathlib import Path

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


def test_no_placeholder_cutoff_years():
    # EuroHPC pages list 31 Dec 2033 as a formal call end; it must never be entered as a cut-off.
    rf = load_routes(DATA / "routes.yaml")
    assert all(c.year < 2030 for r in rf.routes for c in r.cutoffs)


def test_awards_csv_countries_are_known():
    from eugpu.awards.dataset import read_rows
    from eugpu.awards.parse import is_country

    rows = read_rows(DATA / "awards.csv")
    bad = sorted({r["country"] for r in rows if r["country"] and not is_country(r["country"])})
    assert bad == []


def test_org_types_csv_loads():
    from eugpu.awards.orgs import load_overrides

    assert load_overrides(DATA / "org_types.csv")
