from datetime import date

import pytest

from eugpu.render import (
    END,
    START,
    SCOPE_NAMES,
    MarkerError,
    check_readme,
    read_stamp,
    render_table,
    replace_between_markers,
    update_readme,
    who_can_apply,
)
from eugpu.routes import load_routes

TODAY = date(2026, 12, 9)


@pytest.fixture
def rf(fixtures_dir):
    return load_routes(fixtures_dir / "routes_valid.yaml")


def table_rows(block: str) -> list[str]:
    return [line for line in block.splitlines() if line.startswith("| [")]


# render_table -----------------------------------------------------------------


def test_header_columns(rf):
    block = render_table(rf, TODAY)
    assert "| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |" in block


def test_grouping_eu_first_then_countries(rf):
    block = render_table(rf, TODAY)
    assert block.index("### EU-wide") < block.index("### Italy")
    rows = table_rows(block)
    assert rows[0].startswith("| [Test EU Open Route](https://example.org/eu-open)")
    assert rows[1].startswith("| [Test Italian Scheme Università](https://example.org/it-closed)")


def test_cells(rf):
    eu, it = table_rows(render_table(rf, TODAY))
    assert "| Industry only; free for SMEs and startups |" in eu
    assert "| up to 10,000 | up to 3 months | within two weeks |" in eu
    assert "| Open (machine X unavailable) |" in eu
    assert eu.endswith("| 2026-12-15 17:00 CET |")
    assert "| Researchers |" in it  # audience words when no eligibility text
    assert "| — |" in it  # no time_to_access
    assert "| Closed (temporarily) |" in it


def test_next_cutoff_rolls_forward(rf):
    eu, _ = table_rows(render_table(rf, date(2026, 12, 16)))
    assert eu.endswith("| 2027-01-04 17:00 CET |")


def test_next_cutoff_call_closes_label(valid_routes_data, write_yaml):
    valid_routes_data["routes"][1]["call_closes"] = "2026-12-31"
    rf = load_routes(write_yaml(valid_routes_data))
    _, it = table_rows(render_table(rf, TODAY))
    assert it.endswith("| 2026-12-31 (call closes) |")


def test_next_cutoff_any_time(valid_routes_data, write_yaml):
    valid_routes_data["routes"][1].update(status="open", status_note=None)
    rf = load_routes(write_yaml(valid_routes_data))
    _, it = table_rows(render_table(rf, TODAY))
    assert it.endswith("| Any time |")


def test_next_cutoff_dash_when_none(rf):
    _, it = table_rows(render_table(rf, TODAY))
    assert it.endswith("| — |")  # closed, no cut-offs


def test_pipes_and_newlines_escaped(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0]["gpu_hours"] = "a | b\nc"
    rf = load_routes(write_yaml(valid_routes_data))
    eu, _ = table_rows(render_table(rf, TODAY))
    assert "| a \\| b c |" in eu


def test_footer_and_stamp(rf):
    block = render_table(rf, TODAY)
    assert block.startswith("<!-- built: 2026-12-09 -->")
    assert "Last reviewed: 2026-12-01." in block
    assert "confirm on the official page" in block


def test_no_carriage_returns(rf):
    assert "\r" not in render_table(rf, TODAY)


# markers ------------------------------------------------------------------------


def test_replace_between_markers():
    text = f"intro\n{START}\nold\n{END}\noutro\n"
    assert replace_between_markers(text, "new") == f"intro\n{START}\nnew\n{END}\noutro\n"


@pytest.mark.parametrize(
    "text",
    [
        "no markers",
        f"{START} only",
        f"{END} {START}",
        f"{START}{END}{START}{END}",
    ],
)
def test_replace_between_markers_errors(text):
    with pytest.raises(MarkerError):
        replace_between_markers(text, "x")


def test_read_stamp(rf):
    text = f"{START}\n{render_table(rf, TODAY)}\n{END}\n"
    assert read_stamp(text) == TODAY
    assert read_stamp(f"{START}\n{END}") is None


# update / check -------------------------------------------------------------


def readme_with_markers():
    return f"# Title\n\n{START}\n{END}\n\nMore text.\n"


def test_update_readme_writes_table(rf):
    text, changed = update_readme(readme_with_markers(), rf, TODAY)
    assert changed
    assert read_stamp(text) == TODAY
    assert text.startswith("# Title\n") and text.endswith("More text.\n")


def test_update_readme_unchanged_content_keeps_stamp(rf):
    text, _ = update_readme(readme_with_markers(), rf, TODAY)
    # Same table content a day later (no cut-off passed): nothing to write, stamp kept.
    again, changed = update_readme(text, rf, date(2026, 12, 10))
    assert not changed
    assert again == text


def test_update_readme_rewrites_when_cutoff_passes(rf):
    text, _ = update_readme(readme_with_markers(), rf, TODAY)
    again, changed = update_readme(text, rf, date(2026, 12, 16))
    assert changed
    assert read_stamp(again) == date(2026, 12, 16)


def test_check_readme_stable_on_later_day(rf):
    text, _ = update_readme(readme_with_markers(), rf, TODAY)
    assert check_readme(text, rf)


def test_check_readme_fails_after_data_edit(rf, valid_routes_data, write_yaml):
    text, _ = update_readme(readme_with_markers(), rf, TODAY)
    valid_routes_data["routes"][0]["gpu_hours"] = "changed"
    edited = load_routes(write_yaml(valid_routes_data))
    assert not check_readme(text, edited)


def test_check_readme_fails_on_hand_edit(rf):
    text, _ = update_readme(readme_with_markers(), rf, TODAY)
    assert not check_readme(text.replace("up to 10,000", "up to 99,000"), rf)


def test_check_readme_fails_without_stamp(rf):
    assert not check_readme(readme_with_markers(), rf)


@pytest.mark.parametrize("status", ["open", "continuous", "closed"])
def test_next_cutoff_not_yet_published_when_all_past(valid_routes_data, write_yaml, status):
    from eugpu.render import next_cutoff_cell

    valid_routes_data["routes"][0].update(status=status, cutoffs=["2026-11-01", "2026-12-01"])
    valid_routes_data["routes"][0].pop("call_closes")
    route = load_routes(write_yaml(valid_routes_data)).routes[0]
    assert next_cutoff_cell(route, TODAY) == "Not yet published"


def test_next_cutoff_dash_after_call_ended(valid_routes_data, write_yaml):
    from eugpu.render import next_cutoff_cell

    valid_routes_data["routes"][0].update(cutoffs=["2026-11-01"], call_closes="2026-11-30")
    route = load_routes(write_yaml(valid_routes_data)).routes[0]
    assert next_cutoff_cell(route, TODAY) == "—"


def test_table_flags_stale_rows(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0]["verified"] = "2026-10-01"
    rf = load_routes(write_yaml(valid_routes_data))
    table = render_table(rf, TODAY)
    assert "not re-checked for more than 30 days" in table and "Test EU Open Route" in table.split("not re-checked")[1]


def test_table_has_no_stale_note_when_fresh(fixtures_dir):
    rf = load_routes(fixtures_dir / "routes_valid.yaml")
    assert "not re-checked" not in render_table(rf, TODAY)


def test_who_can_apply_when_audience_not_stated(valid_routes_data, write_yaml):
    valid_routes_data["routes"][1].update(audience=[], status="upcoming")
    valid_routes_data["routes"][1].pop("eligibility", None)
    route = load_routes(write_yaml(valid_routes_data)).routes[1]
    assert who_can_apply(route) == "Not stated yet"


def test_scope_names_cover_ai_factory_hosts():
    for code, name in {"LT": "Lithuania", "RO": "Romania", "CZ": "Czechia", "GR": "Greece"}.items():
        assert SCOPE_NAMES[code] == name
