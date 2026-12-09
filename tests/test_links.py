import pytest

from eugpu.links import FEED_URL, calendar_block, subscribe_links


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


def test_calendar_block_contains_all_links():
    block = calendar_block("https://example.github.io/repo/cutoffs.ics")
    links = subscribe_links("https://example.github.io/repo/cutoffs.ics")
    for url in links.values():
        assert f"({url})" in block
    assert "\r" not in block
