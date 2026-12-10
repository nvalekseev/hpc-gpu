"""Watch the source pages: normalize the relevant block, compare with the saved snapshot."""

from __future__ import annotations

import difflib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable, Literal

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from eugpu.sources import Source

Outcome = Literal["unchanged", "changed", "new", "selector-missing", "fetch-failed"]
Fetch = Callable[[str], bytes]

USER_AGENT = "hpc-gpu-checker"
TIMEOUT_SECONDS = 30
MAX_DIFF_CHARS = 50_000

# Elements that start a new line. Everything else (span, a, strong, td, ...) stays inline.
BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "dd", "details", "div", "dl", "dt", "fieldset",
    "figcaption", "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr",
    "li", "main", "nav", "ol", "option", "p", "pre", "section", "select", "summary", "table",
    "tbody", "tfoot", "thead", "tr", "ul",
}
SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "iframe"}


class SelectorMissing(Exception):
    """The CSS selector matched nothing: the page layout probably changed."""


@dataclass
class CheckResult:
    source_id: str
    url: str
    outcome: Outcome
    routes: list[str]
    diff: str | None = None
    error: str | None = None


def _image(el: Tag) -> str:
    # tables are sometimes published as pictures: record the address without host and cache-busting
    # query, so a new version of the picture shows as a change
    path = urllib.parse.urlsplit(el.get("src") or "").path
    label = " ".join((el.get("alt") or "").split())
    return f"[image: {label} {path}]" if label else f"[image: {path}]"


def normalize(html: bytes | str, selector: str, ignore: Iterable[str]) -> str:
    """Text of the selected block: one line per block element, whitespace collapsed."""
    soup = BeautifulSoup(html, "html.parser")
    node = soup.select_one(selector)
    if node is None:
        raise SelectorMissing(f"selector {selector!r} matched nothing")

    lines: list[str] = []
    current: list[str] = []

    def flush() -> None:
        line = " ".join("".join(current).split())
        if line:
            lines.append(line)
        current.clear()

    def walk(el: Tag) -> None:
        for child in el.children:
            if isinstance(child, Comment):
                continue
            if isinstance(child, NavigableString):
                current.append(str(child))
            elif isinstance(child, Tag):
                if child.name in SKIP_TAGS:
                    continue
                if child.name == "br":
                    flush()
                elif child.name == "img":
                    flush()
                    lines.append(_image(child))
                elif child.name in BLOCK_TAGS:
                    flush()
                    walk(child)
                    flush()
                else:
                    current.append(" ")
                    walk(child)
                    current.append(" ")

    walk(node)
    flush()
    patterns = [re.compile(p) for p in ignore]
    kept = [line for line in lines if not any(p.search(line) for p in patterns)]
    return "".join(f"{line}\n" for line in kept)


RETRY_STATUSES = {429, 503}
RETRIES = 3
BACKOFF_SECONDS = 10.0
MAX_WAIT_SECONDS = 60.0


def _open(url: str) -> bytes:  # pragma: no cover - network
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read()


def fetch_with_retry(url: str, opener: Fetch = _open, sleep: Callable[[float], None] = time.sleep) -> bytes:
    """Fetch, retrying on 429/503 (rate limits, with Retry-After) and on network blips (timeouts,
    resets, DNS) with exponential backoff. Other HTTP errors (404, 403) are raised at once."""
    for attempt in range(RETRIES + 1):
        try:
            return opener(url)
        except urllib.error.HTTPError as exc:
            if exc.code not in RETRY_STATUSES or attempt == RETRIES:
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                wait = float(retry_after) if retry_after else BACKOFF_SECONDS * 2**attempt
            except ValueError:  # an HTTP date: use our own backoff
                wait = BACKOFF_SECONDS * 2**attempt
            sleep(max(0.0, min(wait, MAX_WAIT_SECONDS)))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == RETRIES:
                raise
            sleep(BACKOFF_SECONDS * 2**attempt)
    raise AssertionError("unreachable")  # pragma: no cover


def fetch_url(url: str) -> bytes:  # pragma: no cover - network
    return fetch_with_retry(url)


def _truncate(diff: str) -> str:
    if len(diff) <= MAX_DIFF_CHARS:
        return diff
    return diff[:MAX_DIFF_CHARS] + f"\n... diff truncated ({len(diff):,} characters in full)\n"


def _write(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def check_source(source: Source, fetch: Fetch, snapshot_dir: Path) -> CheckResult:
    base = dict(source_id=source.id, url=source.url, routes=list(source.routes))
    try:
        html = fetch(source.url)
    except Exception as exc:  # noqa: BLE001 - any failure to fetch is reported, not raised
        return CheckResult(**base, outcome="fetch-failed", error=f"{type(exc).__name__}: {exc}")
    try:
        text = normalize(html, source.selector, source.ignore)
    except SelectorMissing as exc:
        return CheckResult(**base, outcome="selector-missing", error=str(exc))
    except Exception as exc:  # noqa: BLE001 - a bad selector must not stop the other sources
        return CheckResult(**base, outcome="selector-missing", error=f"selector {source.selector!r}: {exc}")

    snapshot_dir = Path(snapshot_dir)
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    path = snapshot_dir / f"{source.id}.txt"
    if not path.exists():
        _write(path, text)
        return CheckResult(**base, outcome="new")

    with open(path, encoding="utf-8") as f:
        old = f.read()
    if old == text:
        return CheckResult(**base, outcome="unchanged")

    diff = "\n".join(
        difflib.unified_diff(
            old.splitlines(), text.splitlines(),
            fromfile=f"{source.id} (saved)", tofile=f"{source.id} (now)", lineterm="",
        )
    )
    _write(path, text)
    return CheckResult(**base, outcome="changed", diff=_truncate(diff))


def run_checks(
    sources: Iterable[Source], fetch: Fetch, snapshot_dir: Path, pause: float = 1.0
) -> list[CheckResult]:
    results = []
    for i, source in enumerate(sources):
        if i and pause:
            time.sleep(pause)
        results.append(check_source(source, fetch, snapshot_dir))
    return results


def report_json(results: list[CheckResult]) -> str:
    return json.dumps({"results": [asdict(r) for r in results]}, ensure_ascii=False, indent=2) + "\n"
