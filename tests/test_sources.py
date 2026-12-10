import pytest

from eugpu.sources import SourcesError, load_sources

ROUTE_IDS = {"test-eu-open", "test-it-closed"}


def test_load_valid_sources(fixtures_dir):
    sf = load_sources(fixtures_dir / "sources_valid.yaml", ROUTE_IDS)
    assert [s.id for s in sf.sources] == ["test-eu-page", "test-it-page"]
    assert sf.sources[0].ignore == ["^Last updated"]
    assert sf.sources[1].ignore == []


def test_route_ids_covered(fixtures_dir):
    sf = load_sources(fixtures_dir / "sources_valid.yaml", ROUTE_IDS)
    assert sf.covered_route_ids() == ROUTE_IDS


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda d: d["sources"][1].update(id="test-eu-page"), "duplicate source id"),
        (lambda d: d["sources"][0].update(selector="  "), "selector"),
        (lambda d: d["sources"][0].update(selector="main["), "not a valid CSS selector"),
        (lambda d: d["sources"][0].update(routes=["no-such-route"]), "unknown route"),
        (lambda d: d["sources"][0].update(routes=[]), "routes"),
        (lambda d: d["sources"][0].update(url="http://example.org"), "https"),
        (lambda d: d["sources"][0].update(ignore=["(unclosed"]), "ignore"),
        (lambda d: d["sources"][0].update(id="Bad Id"), "kebab-case"),
    ],
)
def test_invalid_sources(valid_sources_data, write_yaml, mutate, message):
    mutate(valid_sources_data)
    with pytest.raises(SourcesError, match=message):
        load_sources(write_yaml(valid_sources_data), ROUTE_IDS)


def test_missing_file_raises(tmp_path):
    with pytest.raises(SourcesError, match="not found"):
        load_sources(tmp_path / "nope.yaml", ROUTE_IDS)
