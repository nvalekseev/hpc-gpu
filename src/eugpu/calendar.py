"""The cut-off calendar: one all-day event per cut-off (and per call closing date)."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

from icalendar import Calendar, Event

from eugpu.render import who_can_apply
from eugpu.routes import Route, RoutesFile

PRODID = "-//hpc-gpu//EU GPU access//EN"
CALNAME = "EU GPU access cut-offs"
UID_DOMAIN = "hpc-gpu"


def _description(route: Route) -> str:
    lines = [who_can_apply(route), f"GPU hours: {route.gpu_hours}"]
    if route.cutoff_time:
        lines.append(f"Cut-off time: {route.cutoff_time}")
    lines += ["Confirm on the official page before applying:", route.url]
    return "\n".join(lines)


def _event(route: Route, when: date, uid: str, summary: str, stamp: datetime) -> Event:
    event = Event()
    event.add("uid", f"{uid}@{UID_DOMAIN}")
    event.add("dtstamp", stamp)
    event.add("dtstart", when)
    event.add("dtend", when + timedelta(days=1))
    event.add("summary", summary)
    event.add("description", _description(route))
    event.add("url", route.url)
    return event


def build_calendar(rf: RoutesFile) -> bytes:
    """Deterministic iCalendar bytes (CRLF line endings, as RFC 5545 requires)."""
    stamp = datetime.combine(rf.last_reviewed, time(0, 0), tzinfo=timezone.utc)
    cal = Calendar()
    cal.add("version", "2.0")
    cal.add("prodid", PRODID)
    cal.add("calscale", "GREGORIAN")
    cal.add("x-wr-calname", CALNAME)
    cal.add("refresh-interval", timedelta(days=1), parameters={"VALUE": "DURATION"})
    cal.add("x-published-ttl", "P1D")

    for route in rf.routes:
        for cutoff in route.cutoffs:
            uid = f"{route.id}-{cutoff:%Y%m%d}"
            cal.add_component(_event(route, cutoff, uid, f"{route.name} cut-off", stamp))
        if route.call_closes and route.call_closes not in route.cutoffs:
            uid = f"{route.id}-closes-{route.call_closes:%Y%m%d}"
            summary = f"{route.name}: call closes"
            cal.add_component(_event(route, route.call_closes, uid, summary, stamp))
    return cal.to_ical()
