import re

import pytest

from eugpu.links import FEED_URL, calendar_block, subscribe_links, subscribe_page


def test_feed_url():
    assert FEED_URL == "https://nvalekseev.github.io/hpc-gpu/cutoffs.ics"


def test_subscribe_links():
    links = subscribe_links("https://example.github.io/repo/cutoffs.ics")
    assert links["https"] == "https://example.github.io/repo/cutoffs.ics"
    assert links["webcal"] == "webcal://example.github.io/repo/cutoffs.ics"
    assert links["google"] == (
        "https://calendar.google.com/calendar/r?cid="
        "webcal%3A%2F%2Fexample.github.io%2Frepo%2Fcutoffs.ics"
    )


def test_subscribe_links_requires_https():
    with pytest.raises(ValueError, match="https"):
        subscribe_links("http://example.org/cutoffs.ics")


def test_subscribe_links_page_and_outlook():
    links = subscribe_links("https://example.github.io/repo/cutoffs.ics")
    assert links["page"] == "https://example.github.io/repo/"
    query = "?url=https%3A%2F%2Fexample.github.io%2Frepo%2Fcutoffs.ics&name=EU%20GPU%20cut-offs"
    assert links["outlook"] == "https://outlook.live.com/calendar/0/addfromweb" + query
    assert links["outlook_work"] == "https://outlook.office.com/calendar/0/addfromweb" + query


def test_calendar_block_links():
    block = calendar_block("https://example.github.io/repo/cutoffs.ics")
    links = subscribe_links("https://example.github.io/repo/cutoffs.ics")
    for key in ("google", "page", "https"):
        assert f"({links[key]})" in block
    assert "\r" not in block


def test_calendar_block_only_https_links():
    """GitHub drops links with any other scheme, webcal included, and leaves bare text."""
    targets = re.findall(r"\]\(([^)]+)\)", calendar_block(FEED_URL))
    assert len(targets) == 3
    assert all(t.startswith("https://") for t in targets)


def test_subscribe_page_has_every_button():
    html = subscribe_page("https://example.github.io/repo/cutoffs.ics")
    links = subscribe_links("https://example.github.io/repo/cutoffs.ics")
    for key in ("google", "webcal", "outlook", "outlook_work", "https"):
        assert f'href="{links[key].replace("&", "&amp;")}"' in html
    assert html.startswith("<!DOCTYPE html>") and '<meta charset="utf-8">' in html
    assert "\r" not in html
