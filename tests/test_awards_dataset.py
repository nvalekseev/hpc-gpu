import pytest

from pathlib import Path

from eugpu.awards.dataset import COLUMNS, crawl, merge, read_rows, write_rows
from eugpu.awards.parse import BASE_URL, FEED_URL, LISTING_URL, parse_feed

F = Path(__file__).parent / "fixtures" / "awards"

DIVA = BASE_URL + "/diva-discrete-verifier-guided-search-unified-multimodal-diffusion_en"
DOLOMITE = BASE_URL + "/dolomite-dns-flow-over-small-roughness-fully-rough-regime_en"
EVITUBLE = BASE_URL + "/results/awarded-projects/evituble-elastoviscoplastic-turbulence-effect-bubbles-and-surfactant_en"


def page(name):
    return (F / name).read_bytes()


def fake_site(last_page_html=None):
    """Listing page 0 (with a pager to 49) is the only listing page we serve; others are empty."""
    pages = {
        LISTING_URL + "?page=0": page("listing_page0.html"),
        DIVA: page("project_academic_node_hours.html"),
        DOLOMITE: page("project_team_core_hours.html"),
        EVITUBLE: page("project_company_gpu_hours.html"),
    }
    fetched = []

    def fetch(url):
        fetched.append(url)
        if url in pages:
            return pages[url]
        if url.startswith(LISTING_URL + "?page="):
            return b"<main><p>no items</p></main>"
        raise OSError(f"404 {url}")

    fetch.fetched = fetched
    return fetch


def test_crawl_fetches_listing_and_new_projects():
    fetch = fake_site()
    rows = crawl(fetch, known_urls=set(), pause=0)
    assert [r["url"] for r in rows] == [DIVA, DOLOMITE, EVITUBLE]
    diva = rows[0]
    assert diva["title"].startswith("DIVA:")
    assert diva["resources"] == "80000" and diva["resource_unit"] == "node hours"
    assert diva["organisation"] == "University of Amsterdam"
    # all 50 listing pages were visited
    assert sum(u.startswith(LISTING_URL) for u in fetch.fetched) == 50


def test_crawl_skips_known_projects():
    fetch = fake_site()
    rows = crawl(fetch, known_urls={DIVA, DOLOMITE}, pause=0)
    assert [r["url"] for r in rows] == [EVITUBLE]
    assert DIVA not in fetch.fetched


def test_crawl_survives_a_failing_project_page(capsys):
    fetch = fake_site()

    def flaky(url):
        if url == DOLOMITE:
            raise OSError("boom")
        return fetch(url)

    rows = crawl(flaky, known_urls=set(), pause=0, cooldown=0)
    assert [r["url"] for r in rows] == [DIVA, EVITUBLE]
    assert "boom" in capsys.readouterr().err


def test_merge_keeps_existing_and_fills_from_feed():
    existing = [{**dict.fromkeys(COLUMNS, ""), "url": "https://www.eurohpc-ju.europa.eu/scaling-open-weights-hybrid-mamba-transformer-25t-tokens_en",
                 "title": "Scaling", "organisation": "Domyn S.p.A.", "country": "Italy", "access_mode": ""}]
    new = [{**dict.fromkeys(COLUMNS, ""), "url": DIVA, "title": "DIVA", "organisation": "University of Amsterdam"}]
    feed = parse_feed(page("feed.xml"))
    rows = merge(existing, new, feed, overrides={})
    assert [r["url"] for r in rows] == sorted([existing[0]["url"], DIVA])
    scaling = next(r for r in rows if "scaling" in r["url"])
    assert scaling["access_mode"] == "AI Large Scale Access"
    assert scaling["call_cut_off"] == "August 2026"
    assert scaling["sectors"] == "Language"
    assert scaling["org_type"] == "company"
    diva = next(r for r in rows if r["url"] == DIVA)
    assert diva["access_mode"] == "" and diva["org_type"] == "university"


def test_merge_does_not_overwrite_known_values():
    url = "https://www.eurohpc-ju.europa.eu/scaling-open-weights-hybrid-mamba-transformer-25t-tokens_en"
    existing = [{**dict.fromkeys(COLUMNS, ""), "url": url, "access_mode": "Regular Access"}]
    rows = merge(existing, [], parse_feed(page("feed.xml")), overrides={})
    assert rows[0]["access_mode"] == "Regular Access"


def test_write_and_read_round_trip(tmp_path):
    rows = merge([], crawl(fake_site(), known_urls=set(), pause=0), {}, overrides={})
    path = tmp_path / "awards.csv"
    write_rows(path, rows)
    raw = path.read_bytes()
    assert b"\r" not in raw
    assert raw.startswith(",".join(COLUMNS).encode())
    assert read_rows(path) == rows
    write_rows(tmp_path / "again.csv", read_rows(path))
    assert (tmp_path / "again.csv").read_bytes() == raw


def test_read_rows_missing_file(tmp_path):
    assert read_rows(tmp_path / "none.csv") == []


def test_feed_url_constant():
    assert FEED_URL == BASE_URL + "/node/350/rss_en"


def test_crawl_retries_a_page_once_after_a_cooldown(capsys):
    fetch = fake_site()
    failed = set()

    def flaky(url):
        if url == LISTING_URL + "?page=3" and url not in failed:
            failed.add(url)
            raise OSError("429 Too Many Requests")
        return fetch(url)

    rows = crawl(flaky, known_urls=set(), pause=0, cooldown=0)
    assert [r["url"] for r in rows] == [DIVA, DOLOMITE, EVITUBLE]
    assert fetch.fetched.count(LISTING_URL + "?page=3") == 1  # the retry succeeded
    assert LISTING_URL + "?page=49" in fetch.fetched


def test_crawl_skips_a_listing_page_that_keeps_failing(capsys):
    fetch = fake_site()

    def flaky(url):
        if url == LISTING_URL + "?page=3":
            raise OSError("429 Too Many Requests")
        return fetch(url)

    rows = crawl(flaky, known_urls=set(), pause=0, cooldown=0)
    assert [r["url"] for r in rows] == [DIVA, DOLOMITE, EVITUBLE]
    assert "page=3" in capsys.readouterr().err
    assert LISTING_URL + "?page=4" in fetch.fetched  # pagination went on


def test_crawl_stops_listing_after_consecutive_failures(capsys):
    fetch = fake_site()

    attempts = []

    def down(url):
        attempts.append(url)
        if url.startswith(LISTING_URL + "?page=") and int(url.rsplit("=", 1)[1]) >= 3:
            raise OSError("429")
        return fetch(url)

    rows = crawl(down, known_urls=set(), pause=0, cooldown=0, max_failures=3)
    assert [r["url"] for r in rows] == [DIVA, DOLOMITE, EVITUBLE]  # projects found so far are still fetched
    assert attempts.count(LISTING_URL + "?page=5") == 2  # tried, cooled down, retried
    assert LISTING_URL + "?page=6" not in attempts  # three failed pages in a row -> stop
    assert "stopping" in capsys.readouterr().err


def test_crawl_stops_after_consecutive_failures(capsys):
    fetch = fake_site()

    def down(url):
        if url.startswith(LISTING_URL):
            return fetch(url)
        raise OSError("429")

    rows = crawl(down, known_urls=set(), pause=0, cooldown=0, max_failures=2)
    assert rows == []
    err = capsys.readouterr().err
    assert "stopping" in err


def test_crawl_max_projects():
    rows = crawl(fake_site(), known_urls=set(), pause=0, max_projects=2)
    assert [r["url"] for r in rows] == [DIVA, DOLOMITE]


def test_clean_row_repairs_old_parses():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "organisation": "Paulo Silva", "country": "University of Coimbra - Portugal",
         "resource_unit": "GPU-hours", "other_organisations": "University of Calabria; Gran Sasso Science Institute ;"}
    clean_row(r)
    assert (r["pi"], r["organisation"], r["country"]) == ("Paulo Silva", "University of Coimbra", "Portugal")
    assert r["resource_unit"] == "GPU hours"
    assert r["other_organisations"] == "University of Calabria; Gran Sasso Science Institute"
    before = dict(r)
    clean_row(r)
    assert r == before  # idempotent


def test_clean_row_country_punctuation():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "organisation": "University of Genoa", "country": "Italy."}
    clean_row(r)
    assert r["country"] == "Italy" and r["pi"] == ""


@pytest.mark.parametrize(
    "fields, expected",
    [
        ({"organisation": "Tinne Tuytelaars", "country": "KU Leuven Belgium"}, ("Tinne Tuytelaars", "KU Leuven", "Belgium")),
        ({"organisation": "Finland", "country": ""}, ("", "", "Finland")),
        ({"organisation": "Lindholmen Science Park AB - Sweden", "country": ""}, ("", "Lindholmen Science Park AB", "Sweden")),
        ({"pi": "A B", "organisation": "University of Genoa", "country": "Italy"}, ("A B", "University of Genoa", "Italy")),
    ],
)
def test_clean_row_country_aware(fields, expected):
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), **fields}
    clean_row(r)
    assert (r["pi"], r["organisation"], r["country"]) == expected
    before = dict(r)
    assert clean_row(r) == before


def test_crawl_saves_in_batches():
    saved = []
    rows = crawl(fake_site(), known_urls=set(), pause=0, on_batch=lambda rs: saved.append(len(rs)), batch_size=2)
    assert len(rows) == 3
    assert saved == [2, 3]  # every 2 new rows, then once at the end


def test_clean_row_normalises_partition():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "partition": "Leonardo BOOSTER, MN5 GPP"}
    clean_row(r)
    assert r["partition"] == "Leonardo Booster / MareNostrum 5 GPP"
    assert clean_row(dict(r)) == r


def test_unknown_country_never_replaces_the_organisation():
    from eugpu.awards.parse import FeedFacts

    r = {**dict.fromkeys(COLUMNS, ""), "url": "https://x/a_en", "pi": "Jane Doe",
         "organisation": "National Taiwan University", "country": "Taiwan"}
    feed = {"/a_en": FeedFacts(country="Taiwan")}  # url https://x/a_en
    once = merge([r], [], feed, {})[0]
    twice = merge([once], [], feed, {})[0]
    assert (twice["pi"], twice["organisation"], twice["country"]) == ("Jane Doe", "National Taiwan University", "Taiwan")


def test_clean_row_splits_multi_institution_cells():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "country": "Ireland",
         "organisation": "Swansea University, United Kingdom; University of Liverpool, United Kingdom; "
                         "Trinity College, Dublin, Ireland"}
    clean_row(r)
    assert (r["organisation"], r["country"]) == ("Swansea University", "United Kingdom")
    assert r["other_organisations"] == "University of Liverpool; Trinity College, Dublin"
    assert clean_row(dict(r)) == r


def test_clean_row_strips_trailing_country_from_organisation():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "country": "Italy",
         "organisation": "Institute for Plasma Science and Technology, CNR, Milano, Italy"}
    clean_row(r)
    assert r["organisation"] == "Institute for Plasma Science and Technology, CNR, Milano"


def test_aliases_merge_spellings():
    r = {**dict.fromkeys(COLUMNS, ""), "url": "https://x/a_en", "organisation": "Barcelona Supercomputing Centr e"}
    [out] = merge([r], [], {}, {}, aliases={"Barcelona Supercomputing Centr e": "Barcelona Supercomputing Center"})
    assert out["organisation"] == "Barcelona Supercomputing Center"
    assert out["org_type"] == "research-centre"


def test_feed_facts_do_not_leak_to_a_same_named_older_award():
    from eugpu.awards.parse import FeedFacts

    new = {**dict.fromkeys(COLUMNS, ""), "url": BASE_URL + "/plasma_en"}
    old = {**dict.fromkeys(COLUMNS, ""), "url": BASE_URL + "/results/awarded-projects/plasma_en"}
    rows = merge([new, old], [], {"/plasma_en": FeedFacts(access_mode="Regular Access")}, {})
    by_url = {r["url"]: r for r in rows}
    assert by_url[new["url"]]["access_mode"] == "Regular Access"
    assert by_url[old["url"]]["access_mode"] == ""


def test_merge_drops_a_republished_duplicate():
    base = {**dict.fromkeys(COLUMNS, ""), "title": "Improving the Accuracy", "partition": "Leonardo Booster",
            "resources": "52704", "resource_unit": "node hours", "pi": "Stefan Vuckovic"}
    dup = {**base, "url": BASE_URL + "/improving-accuracy-0_en"}
    keep = {**base, "url": BASE_URL + "/improving-accuracy_en", "allocation_period": "February 2026 - August 2026"}
    rows = merge([dup, keep], [], {}, {})
    assert [r["url"] for r in rows] == [keep["url"]]


def test_merge_keeps_same_title_with_different_awards():
    a = {**dict.fromkeys(COLUMNS, ""), "url": BASE_URL + "/x_en", "title": "Plasma", "resources": "140000"}
    b = {**a, "url": BASE_URL + "/results/awarded-projects/x_en", "resources": "37000000"}
    assert len(merge([a, b], [], {}, {})) == 2


def test_clean_row_drops_co_pi_names_from_partners():
    from eugpu.awards.dataset import clean_row

    r = {**dict.fromkeys(COLUMNS, ""), "other_organisations": "Ludwig Schmidt, LAION; Brookhaven National Lab, Riken"}
    clean_row(r)
    assert r["other_organisations"] == "LAION; Brookhaven National Lab, Riken"
    assert clean_row(dict(r)) == r
