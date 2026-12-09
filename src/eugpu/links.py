"""Links for subscribing to the cut-off calendar, and the README section that shows them."""

from __future__ import annotations

from urllib.parse import quote

FEED_URL = "https://nvalekseev.github.io/hpc-gpu/cutoffs.ics"
CAL_START = "<!-- calendar:start -->"
CAL_END = "<!-- calendar:end -->"


def subscribe_links(feed_url: str) -> dict[str, str]:
    if not feed_url.startswith("https://"):
        raise ValueError(f"feed url {feed_url!r} must start with https://")
    webcal = "webcal://" + feed_url.removeprefix("https://")
    return {
        "google": "https://calendar.google.com/calendar/r?cid=" + quote(webcal, safe=""),
        "webcal": webcal,
        "https": feed_url,
    }


def calendar_block(feed_url: str) -> str:
    links = subscribe_links(feed_url)
    return "\n".join(
        [
            "Every cut-off and closing date in the table, as a calendar that updates itself:",
            "",
            f"- [Add to Google Calendar]({links['google']})",
            f"- [Add to Apple Calendar or Outlook]({links['webcal']}) (webcal link)",
            f"- [Calendar file]({links['https']}) for any other calendar app: subscribe by URL",
        ]
    )
