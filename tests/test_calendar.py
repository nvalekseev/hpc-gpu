from datetime import date, datetime, timezone

import pytest
from icalendar import Calendar

from eugpu.calendar import build_calendar
from eugpu.routes import load_routes


@pytest.fixture
def rf(fixtures_dir):
    return load_routes(fixtures_dir / "routes_valid.yaml")


def events(ics: bytes):
    return [c for c in Calendar.from_ical(ics).walk("VEVENT")]


def test_calendar_properties(rf):
    cal = Calendar.from_ical(build_calendar(rf))
    assert str(cal["VERSION"]) == "2.0"
    assert str(cal["PRODID"]) == "-//hpc-gpu//EU GPU access//EN"
    assert str(cal["X-WR-CALNAME"]) == "EU GPU access cut-offs"
    assert b"REFRESH-INTERVAL;VALUE=DURATION:P1D" in build_calendar(rf)


def test_one_event_per_cutoff_plus_call_close(rf):
    evs = events(build_calendar(rf))
    # test-eu-open: 3 cut-offs; call_closes 2027-01-04 is already a cut-off, so no extra event.
    assert len(evs) == 3
    assert [e.decoded("DTSTART") for e in evs] == [date(2026, 11, 1), date(2026, 12, 15), date(2027, 1, 4)]


def test_all_day_event_fields(rf):
    ev = events(build_calendar(rf))[1]
    assert ev.decoded("DTSTART") == date(2026, 12, 15)
    assert ev.decoded("DTEND") == date(2026, 12, 16)
    assert str(ev["UID"]) == "test-eu-open-20261215@hpc-gpu"
    assert ev.decoded("DTSTAMP") == datetime(2026, 12, 1, tzinfo=timezone.utc)  # last_reviewed
    assert str(ev["SUMMARY"]) == "Test EU Open Route cut-off"
    assert str(ev["URL"]) == "https://example.org/eu-open"
    description = str(ev["DESCRIPTION"])
    for part in ["Industry only; free for SMEs and startups", "GPU hours: up to 10,000",
                 "Cut-off time: 17:00 CET", "https://example.org/eu-open"]:
        assert part in description


def test_call_closes_event_when_not_a_cutoff(valid_routes_data, write_yaml):
    valid_routes_data["routes"][1]["call_closes"] = "2026-12-31"
    rf = load_routes(write_yaml(valid_routes_data))
    closing = [e for e in events(build_calendar(rf)) if "test-it-closed" in str(e["UID"])]
    assert len(closing) == 1
    assert str(closing[0]["UID"]) == "test-it-closed-closes-20261231@hpc-gpu"
    assert str(closing[0]["SUMMARY"]) == "Test Italian Scheme Università: call closes"


def test_routes_without_dates_have_no_events(rf):
    uids = [str(e["UID"]) for e in events(build_calendar(rf))]
    assert not any("test-it-closed" in uid for uid in uids)


def test_deterministic_and_parseable(rf):
    first, second = build_calendar(rf), build_calendar(rf)
    assert first == second
    assert first.startswith(b"BEGIN:VCALENDAR\r\n")
    Calendar.from_ical(first)
