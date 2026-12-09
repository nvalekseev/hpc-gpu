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
