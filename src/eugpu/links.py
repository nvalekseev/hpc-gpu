"""Links for subscribing to the cut-off calendar: the README section and the page that holds the buttons."""

from __future__ import annotations

from html import escape
from urllib.parse import quote

FEED_URL = "https://nvalekseev.github.io/hpc-gpu/cutoffs.ics"
REPO_URL = "https://github.com/nvalekseev/hpc-gpu"
CALENDAR_NAME = "EU GPU cut-offs"
CAL_START = "<!-- calendar:start -->"
CAL_END = "<!-- calendar:end -->"


def subscribe_links(feed_url: str) -> dict[str, str]:
    if not feed_url.startswith("https://"):
        raise ValueError(f"feed url {feed_url!r} must start with https://")
    webcal = "webcal://" + feed_url.removeprefix("https://")
    outlook = f"calendar/0/addfromweb?url={quote(feed_url, safe='')}&name={quote(CALENDAR_NAME)}"
    return {
        "google": "https://calendar.google.com/calendar/r?cid=" + quote(webcal, safe=""),
        "webcal": webcal,
        "outlook": f"https://outlook.live.com/{outlook}",
        "outlook_work": f"https://outlook.office.com/{outlook}",
        "https": feed_url,
        "page": feed_url.rsplit("/", 1)[0] + "/",
    }


def calendar_block(feed_url: str) -> str:
    # https links only: GitHub removes webcal:// links and leaves bare text, so those are on the page.
    links = subscribe_links(feed_url)
    return "\n".join(
        [
            "Every cut-off and closing date in the table, as a calendar that updates itself:",
            "",
            f"- [Add to Google Calendar]({links['google']})",
            f"- [Add to Apple Calendar or Outlook]({links['page']}): opens a page with a button for each app",
            f"- [Calendar file]({links['https']}) for any other calendar app: subscribe by URL",
        ]
    )


def subscribe_page(feed_url: str) -> str:
    links = subscribe_links(feed_url)
    buttons = "\n".join(
        f'<li><a href="{escape(links[key])}">{label}</a></li>'
        for key, label in [
            ("webcal", "Apple Calendar, or Outlook installed on this computer"),
            ("outlook", "Outlook.com (personal account)"),
            ("outlook_work", "Outlook on the web (work or school account)"),
            ("google", "Google Calendar"),
        ]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{CALENDAR_NAME}: add the calendar</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 1rem/1.5 system-ui, sans-serif; max-width: 36rem; margin: 3rem auto; padding: 0 1rem; }}
ul {{ list-style: none; padding: 0; }}
li a {{ display: block; margin: .6rem 0; padding: .75rem 1rem; border: 1px solid; border-radius: .5rem;
  text-decoration: none; }}
li a:hover, li a:focus {{ text-decoration: underline; }}
code {{ overflow-wrap: anywhere; }}
</style>
</head>
<body>
<h1>{CALENDAR_NAME}</h1>
<p>Application deadlines for public GPU compute in Europe, as a calendar that updates itself.
Choose your calendar app:</p>
<ul>
{buttons}
</ul>
<p>Any other app: choose "subscribe by URL" and paste<br>
<a href="{escape(links['https'])}"><code>{escape(links['https'])}</code></a></p>
<p><a href="{REPO_URL}#readme">See all programmes and conditions</a></p>
</body>
</html>
"""
