from datetime import date

import pytest

from eugpu.routes import (
    RoutesError,
    display_status,
    load_routes,
    next_cutoff,
    route_warnings,
)

TODAY = date(2026, 12, 9)


def test_load_valid_routes(fixtures_dir):
    rf = load_routes(fixtures_dir / "routes_valid.yaml")
    assert rf.last_reviewed == date(2026, 12, 1)
    assert [r.id for r in rf.routes] == ["test-eu-open", "test-it-closed"]
    first = rf.routes[0]
    assert first.audience == ["startup", "sme"]
    assert first.cutoffs == [date(2026, 11, 1), date(2026, 12, 15), date(2027, 1, 4)]
    assert first.cutoff_time == "17:00 CET"
    assert first.machines == ["Machine A", "Machine B"]
    assert first.eligibility == "Industry only; free for SMEs and startups"


def test_optional_fields_default(fixtures_dir):
    second = load_routes(fixtures_dir / "routes_valid.yaml").routes[1]
    assert second.cutoffs == []
    assert second.call_closes is None
    assert second.machines == []
    assert second.time_to_access is None
    assert second.cutoff_time is None
    assert second.eligibility is None


def test_utf8_round_trip(fixtures_dir):
    second = load_routes(fixtures_dir / "routes_valid.yaml").routes[1]
    assert second.name.endswith("Università")


def test_missing_file_raises(tmp_path):
    with pytest.raises(RoutesError, match="not found"):
        load_routes(tmp_path / "nope.yaml")


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda d: d["routes"][0].pop("name"), "name"),
        (lambda d: d["routes"][0].update(status="maybe"), "status"),
        (lambda d: d["routes"][0].update(audience=["aliens"]), "audience"),
        (lambda d: d["routes"][0].update(audience=[]), "audience"),
        (lambda d: d["routes"][1].update(audience=[], status="open"), "audience"),
        (lambda d: d["routes"][1].update(id="test-eu-open"), "duplicate route id"),
        (lambda d: d["routes"][0].update(id="Test_EU"), "kebab-case"),
        (lambda d: d["routes"][0].update(cutoffs=["2027-01-04", "2026-12-15"]), "sorted"),
        (lambda d: d["routes"][0].update(cutoffs=["2026-12-15", "2026-12-15"]), "listed twice"),
        (lambda d: d["routes"][0].update(call_closes="2026-12-01"), "call_closes"),
        (lambda d: d["routes"][0].update(url="http://example.org"), "https"),
        (lambda d: d["routes"][0].update(scope="Italy"), "scope"),
        (lambda d: d["routes"][0].update(unexpected="x"), "unexpected"),
        (lambda d: d.update(routes=[]), "routes"),
    ],
)
def test_invalid_routes(valid_routes_data, write_yaml, mutate, message):
    mutate(valid_routes_data)
    path = write_yaml(valid_routes_data)
    with pytest.raises(RoutesError, match=message):
        load_routes(path)


def test_cost_may_be_not_stated(valid_routes_data, write_yaml):
    # several AI Factories agree costs in a meeting and publish none
    valid_routes_data["routes"][0]["cost"] = "not-stated"
    assert load_routes(write_yaml(valid_routes_data)).routes[0].cost == "not-stated"


def test_upcoming_route_may_leave_audience_empty(valid_routes_data, write_yaml):
    # a factory that is still being built often does not say yet whom it will serve
    valid_routes_data["routes"][1].update(audience=[], status="upcoming")
    rf = load_routes(write_yaml(valid_routes_data))
    assert rf.routes[1].audience == []


def test_warning_closed_route_with_future_cutoffs(valid_routes_data, write_yaml):
    valid_routes_data["routes"][1]["cutoffs"] = ["2027-02-01"]
    rf = load_routes(write_yaml(valid_routes_data))
    warnings = route_warnings(rf, TODAY)
    assert any("test-it-closed" in w and "future cut-offs" in w for w in warnings)


def test_warning_stale_verified(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0]["verified"] = "2026-10-01"
    rf = load_routes(write_yaml(valid_routes_data))
    warnings = route_warnings(rf, TODAY)
    assert any("test-eu-open" in w and "verified" in w for w in warnings)


def test_no_warnings_on_fresh_valid_data(fixtures_dir):
    rf = load_routes(fixtures_dir / "routes_valid.yaml")
    assert route_warnings(rf, TODAY) == []


# next_cutoff ---------------------------------------------------------------


def _route(valid_routes_data, write_yaml, **changes):
    valid_routes_data["routes"][0].update(changes)
    return load_routes(write_yaml(valid_routes_data)).routes[0]


def test_next_cutoff_first_future(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml)
    assert next_cutoff(route, TODAY) == date(2026, 12, 15)


def test_next_cutoff_today_counts(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml)
    assert next_cutoff(route, date(2026, 12, 15)) == date(2026, 12, 15)


def test_next_cutoff_falls_back_to_call_closes(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml, cutoffs=["2026-11-01"], call_closes="2027-03-01")
    assert next_cutoff(route, TODAY) == date(2027, 3, 1)


def test_next_cutoff_none(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml, cutoffs=["2026-11-01"], call_closes="2026-11-30")
    assert next_cutoff(route, TODAY) is None


# display_status --------------------------------------------------------------


@pytest.mark.parametrize(
    "status, word",
    [("open", "Open"), ("closed", "Closed"), ("continuous", "Continuous"), ("upcoming", "Upcoming")],
)
def test_display_status_words(valid_routes_data, write_yaml, status, word):
    route = _route(valid_routes_data, write_yaml, status=status, status_note=None)
    assert display_status(route, TODAY) == word


def test_display_status_appends_note(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml, status="closed", status_note="temporarily")
    assert display_status(route, TODAY) == "Closed (temporarily)"


def test_display_status_closed_after_call_closes(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml, status="open", cutoffs=["2026-11-01"], call_closes="2026-12-01")
    assert display_status(route, TODAY) == "Closed (call ended 2026-12-01)"


def test_display_status_open_on_closing_day(valid_routes_data, write_yaml):
    route = _route(valid_routes_data, write_yaml, status="open", status_note=None, cutoffs=["2026-11-01"], call_closes="2026-12-09")
    assert display_status(route, TODAY) == "Open"


def test_warning_open_route_with_only_past_cutoffs(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0].update(cutoffs=["2026-11-01", "2026-12-01"])
    valid_routes_data["routes"][0].pop("call_closes")
    rf = load_routes(write_yaml(valid_routes_data))
    warnings = route_warnings(rf, TODAY)
    assert any("test-eu-open" in w and "no future cut-off" in w for w in warnings)


def test_no_past_cutoff_warning_when_call_closes_ahead(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0].update(cutoffs=["2026-11-01"], call_closes="2027-03-01")
    rf = load_routes(write_yaml(valid_routes_data))
    assert not any("no future cut-off" in w for w in route_warnings(rf, TODAY))


def test_warning_verified_in_the_future(valid_routes_data, write_yaml):
    valid_routes_data["routes"][0]["verified"] = "2030-01-01"
    rf = load_routes(write_yaml(valid_routes_data))
    assert any("test-eu-open" in w and "in the future" in w for w in route_warnings(rf, TODAY))


def test_stale_routes_lists_ids(valid_routes_data, write_yaml):
    from eugpu.routes import stale_routes

    valid_routes_data["routes"][0]["verified"] = "2026-10-01"
    rf = load_routes(write_yaml(valid_routes_data))
    assert [r.id for r in stale_routes(rf, TODAY)] == ["test-eu-open"]
    assert stale_routes(rf, date(2026, 10, 2)) == []
