import json
from pathlib import Path

import pytest

from eugpu.check import (
    MAX_DIFF_CHARS,
    SelectorMissing,
    check_source,
    normalize,
    report_json,
    run_checks,
)
from eugpu.sources import Source

PAGES = Path(__file__).parent / "fixtures" / "pages"
URL = "https://example.org/fast-lane"


def page(name: str) -> bytes:
    return (PAGES / f"{name}.html").read_bytes()


def source(**changes) -> Source:
    data = dict(id="test-fast-lane", url=URL, selector=".content-region",
                routes=["test-eu-open"], ignore=["^Last updated"])
    data.update(changes)
    return Source(**data)


def fetch_from(name: str):
    return lambda url: page(name)


# normalize ------------------------------------------------------------------


def test_normalize_lines():
    text = normalize(page("original"), ".content-region", [])
    assert text.splitlines() == [
        "Test Fast Lane Access",
        "Status",
        "Open",
        "Deadline dates",
        "15 Dec 2026, 10:00 / 4 Jan 2027, 10:00 (CET)",
        "Call status: Open",
        "This access is for users needing up to 50,000 GPU hours for a maximum of 3 months.",
        "Access within 4 working days",
        "Università partners welcome",
        "Last updated: 1 December 2026",
    ]
    assert text.endswith("\n")


def test_normalize_ignore_patterns():
    text = normalize(page("original"), ".content-region", ["^Last updated"])
    assert "Last updated" not in text


def test_normalize_skips_scripts_and_outside_selector():
    text = normalize(page("original"), "body", [])
    assert "ignore me" not in text and ".x{color" not in text
    assert "Home News" in text  # inline links stay on one line


def test_normalize_cosmetic_change_is_invisible():
    ignore = ["^Last updated"]
    assert normalize(page("original"), ".content-region", ignore) == normalize(
        page("cosmetic"), ".content-region", ignore
    )


def test_normalize_selector_missing():
    with pytest.raises(SelectorMissing):
        normalize(page("layout_changed"), ".content-region", [])


def test_normalize_accepts_str():
    assert normalize("<div id='a'><p>x</p></div>", "#a", []) == "x\n"


# check_source -------------------------------------------------------------------


def test_new_saves_snapshot(tmp_path):
    result = check_source(source(), fetch_from("original"), tmp_path)
    assert result.outcome == "new"
    saved = (tmp_path / "test-fast-lane.txt").read_bytes()
    assert b"\r" not in saved and "Università".encode("utf-8") in saved


def test_unchanged(tmp_path):
    check_source(source(), fetch_from("original"), tmp_path)
    result = check_source(source(), fetch_from("cosmetic"), tmp_path)
    assert result.outcome == "unchanged"
    assert result.diff is None


def test_changed_has_diff_and_updates_snapshot(tmp_path):
    check_source(source(), fetch_from("original"), tmp_path)
    result = check_source(source(), fetch_from("status_changed"), tmp_path)
    assert result.outcome == "changed"
    assert "-Call status: Open" in result.diff
    assert "+Call status: Temporarily closed" in result.diff
    assert "Temporarily closed" in (tmp_path / "test-fast-lane.txt").read_text(encoding="utf-8")


def test_selector_missing_keeps_snapshot(tmp_path):
    check_source(source(), fetch_from("original"), tmp_path)
    before = (tmp_path / "test-fast-lane.txt").read_bytes()
    result = check_source(source(), fetch_from("layout_changed"), tmp_path)
    assert result.outcome == "selector-missing"
    assert (tmp_path / "test-fast-lane.txt").read_bytes() == before


def test_fetch_failed_keeps_snapshot(tmp_path):
    check_source(source(), fetch_from("original"), tmp_path)
    before = (tmp_path / "test-fast-lane.txt").read_bytes()

    def boom(url):
        raise OSError("HTTP Error 503: Service Unavailable")

    result = check_source(source(), boom, tmp_path)
    assert result.outcome == "fetch-failed"
    assert "503" in result.error
    assert (tmp_path / "test-fast-lane.txt").read_bytes() == before


def test_diff_truncated(tmp_path):
    (tmp_path / "test-fast-lane.txt").write_text("old\n" * 30_000, encoding="utf-8")
    result = check_source(source(), fetch_from("original"), tmp_path)
    assert result.outcome == "changed"
    assert len(result.diff) <= MAX_DIFF_CHARS + 200
    assert "diff truncated" in result.diff


# run_checks / report ----------------------------------------------------------


def test_run_checks_and_report(tmp_path):
    sources = [source(), source(id="other-page", url="https://example.org/other")]

    def fetch(url):
        if url == URL:
            return page("original")
        raise TimeoutError("timed out")

    results = run_checks(sources, fetch, tmp_path, pause=0)
    report = json.loads(report_json(results))
    assert [r["source_id"] for r in report["results"]] == ["test-fast-lane", "other-page"]
    first, second = report["results"]
    assert first == {
        "source_id": "test-fast-lane",
        "url": URL,
        "outcome": "new",
        "routes": ["test-eu-open"],
        "diff": None,
        "error": None,
    }
    assert second["outcome"] == "fetch-failed"
    assert "timed out" in second["error"]


# fetch_with_retry -----------------------------------------------------------------

import urllib.error  # noqa: E402

from eugpu.check import fetch_with_retry  # noqa: E402


def http_error(code, retry_after=None):
    headers = {"Retry-After": retry_after} if retry_after else {}
    return urllib.error.HTTPError(URL, code, "err", headers, None)


def scripted_opener(*steps):
    calls = []

    def opener(url):
        calls.append(url)
        step = steps[len(calls) - 1]
        if isinstance(step, Exception):
            raise step
        return step

    opener.calls = calls
    return opener


def test_retry_on_429_then_success():
    slept = []
    opener = scripted_opener(http_error(429, "7"), b"ok")
    assert fetch_with_retry(URL, opener=opener, sleep=slept.append) == b"ok"
    assert slept == [7.0]


def test_retry_backoff_without_retry_after():
    slept = []
    opener = scripted_opener(http_error(503), http_error(429), b"ok")
    assert fetch_with_retry(URL, opener=opener, sleep=slept.append) == b"ok"
    assert slept == [10.0, 20.0]


def test_retry_after_is_capped():
    slept = []
    opener = scripted_opener(http_error(429, "3600"), b"ok")
    fetch_with_retry(URL, opener=opener, sleep=slept.append)
    assert slept == [60.0]


def test_gives_up_after_retries():
    opener = scripted_opener(*[http_error(429)] * 4)
    with pytest.raises(urllib.error.HTTPError):
        fetch_with_retry(URL, opener=opener, sleep=lambda s: None)
    assert len(opener.calls) == 4


def test_no_retry_on_404():
    opener = scripted_opener(http_error(404))
    with pytest.raises(urllib.error.HTTPError):
        fetch_with_retry(URL, opener=opener, sleep=lambda s: None)
    assert len(opener.calls) == 1


def test_bad_selector_is_reported_not_raised(tmp_path):
    bad = source().model_copy(update={"selector": "main["})  # skips validation, as a hand-built Source could
    result = check_source(bad, fetch_from("original"), tmp_path)
    assert result.outcome == "selector-missing"
    assert "main[" in result.error


@pytest.mark.parametrize(
    "error",
    [urllib.error.URLError("temporary failure in name resolution"), TimeoutError("timed out"),
     ConnectionResetError("reset by peer")],
)
def test_network_blips_are_retried(error):
    slept = []
    opener = scripted_opener(error, b"ok")
    assert fetch_with_retry(URL, opener=opener, sleep=slept.append) == b"ok"
    assert slept == [10.0]


def test_network_error_raised_after_retries():
    opener = scripted_opener(*[TimeoutError("timed out")] * 4)
    with pytest.raises(TimeoutError):
        fetch_with_retry(URL, opener=opener, sleep=lambda s: None)
    assert len(opener.calls) == 4


def test_negative_retry_after_does_not_crash():
    slept = []
    fetch_with_retry(URL, opener=scripted_opener(http_error(429, "-1"), b"ok"), sleep=slept.append)
    assert slept == [0.0]


def test_images_are_recorded_by_address():
    html = """<main><p>The systems are:</p>
      <div><img alt="Systems for Playground" src="https://x.eu/files/2026-09/Systems%20v2.png?itok=abc"></div>
      <iframe title="Cookie widget" src="https://consent.example/"></iframe><p>Footnote</p></main>"""
    text = normalize(html, "main", [])
    assert text == "The systems are:\n[image: Systems for Playground /files/2026-09/Systems%20v2.png]\nFootnote\n"


def test_new_image_version_is_a_change():
    old = '<main><img alt="T" src="/f/2026-09/t%20v2.png?itok=a"></main>'
    new = '<main><img alt="T" src="/f/2026-12/t%20v3.png?itok=b"></main>'
    assert normalize(old, "main", []) != normalize(new, "main", [])
    assert normalize(old, "main", []) == normalize(old.replace("itok=a", "itok=z"), "main", [])
