from datetime import date

import pytest

from eugpu.awards.analyse import (
    by_country,
    by_org_type,
    by_partition,
    format_units,
    italy_projects,
    top_organisations,
    write_analyses,
)
from eugpu.awards.dataset import COLUMNS


def row(**values):
    r = dict.fromkeys(COLUMNS, "")
    r.update(values)
    return r


@pytest.fixture
def rows():
    return [
        row(url="https://x/1", title="LLM A", country="Italy", organisation="Domyn S.p.A.", org_type="company",
            partition="MareNostrum 5 ACC", resources="100000", resource_unit="GPU hours",
            access_mode="AI Large Scale Access"),
        row(url="https://x/2", title="Physics B", country="Italy", organisation="Politecnico di Milano",
            org_type="university", partition="Leonardo Booster", resources="50000", resource_unit="node hours"),
        row(url="https://x/3", title="LLM C", country="Italy", organisation="Domyn S.p.A.", org_type="company",
            partition="Leonardo Booster", resources="20000", resource_unit="GPU hours"),
        row(url="https://x/4", title="Bio D", country="Germany", organisation="Example GmbH", org_type="company",
            partition="LUMI-G", resources="", resource_unit=""),
        row(url="https://x/5", title="E", country="", organisation="", org_type="unknown",
            partition="LUMI-G", resources="10", resource_unit="core hours"),
    ]


def test_format_units():
    assert format_units({"GPU hours": 120000, "node hours": 50000}) == "120,000 GPU hours; 50,000 node hours"
    assert format_units({}) == "—"


def test_by_country(rows):
    result = by_country(rows)
    assert result[0] == ("Italy", 3, {"GPU hours": 120000, "GPU node hours": 50000})
    assert result[1] == ("Germany", 1, {})
    assert result[2] == ("(not stated)", 1, {"core hours": 10})


def test_by_org_type_within_country(rows):
    assert by_org_type(rows, "Italy") == [
        ("company", 2, {"GPU hours": 120000}),
        ("university", 1, {"GPU node hours": 50000}),
    ]


def test_by_partition(rows):
    result = dict((p, (n, u)) for p, n, u in by_partition(rows))
    assert result["Leonardo Booster"] == (2, {"GPU node hours": 50000, "GPU hours": 20000})
    assert result["LUMI-G"][0] == 2


def test_top_organisations(rows):
    top = top_organisations(rows, n=2)
    assert top[0] == ("Domyn S.p.A.", "Italy", "company", 2, {"GPU hours": 120000})
    assert len(top) == 2


def test_italy_projects_companies_first(rows):
    titles = [r["title"] for r in italy_projects(rows)]
    assert titles == ["LLM A", "LLM C", "Physics B"]


def test_write_analyses(tmp_path, rows):
    paths = write_analyses(rows, tmp_path, crawled_on=date(2026, 12, 9))
    names = sorted(p.name for p in paths)
    assert names == ["by-country.md", "by-partition.md", "italy.md", "top-organisations.md"]
    italy = (tmp_path / "italy.md").read_text(encoding="utf-8")
    assert "2026-12-09" in italy
    assert "Playground" in italy  # coverage caveat
    assert "[LLM A](https://x/1)" in italy
    assert "| company | 2 | 120,000 GPU hours |" in italy
    for p in paths:
        assert b"\r" not in p.read_bytes()


@pytest.mark.parametrize(
    "partition, unit",
    [("LUMI-G", "GPU node hours"), ("LUMI-C", "CPU node hours"), ("MareNostrum 5 GPP", "CPU node hours"),
     ("LUMI-C / LUMI-G", "node hours (mixed or unknown)"), ("Some New System", "node hours (mixed or unknown)"),
     ("", "node hours (mixed or unknown)")],
)
def test_node_hours_kept_apart_by_partition_kind(partition, unit):
    from eugpu.awards.analyse import _units

    assert _units([row(partition=partition, resources="10", resource_unit="node hours")]) == {unit: 10}


def test_italy_wording(tmp_path, rows):
    write_analyses(rows, tmp_path, crawled_on=date(2026, 12, 9))
    italy = (tmp_path / "italy.md").read_text(encoding="utf-8")
    assert "3 projects whose lead organisation is in Italy" in italy
    assert "GPU node hours" in italy and "kept apart for GPU and CPU partitions" in italy
