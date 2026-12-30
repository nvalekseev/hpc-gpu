# EU GPU access — notes for Claude

Public GPU compute routes in Europe: a generated README table, an `.ics` cut-off calendar, a weekly page
checker, a dataset of EuroHPC awarded projects, and the `eu-gpu-access` skill.

## Rules

- **Data first.** Facts live in `data/routes.yaml`. Never edit the README table or the calendar section by
  hand: run `python -m eugpu build`. CI runs `python -m eugpu build --check`.
- **Never guess a date or a status.** Copy facts from the official page in `url`, set the row's `verified`
  date, and `last_reviewed` after a full review. EuroHPC pages list "31 Dec 2033" as a formal call end; it is
  not a cut-off.
- **Files are UTF-8 with LF.** Read with `encoding="utf-8"`, write with `newline="\n"`; the `.ics` is written
  as bytes (CRLF is required there). The dev machine is Windows, CI is Ubuntu.
- **Be polite to the sources.** Generic `User-Agent: hpc-gpu-checker`, pauses between requests, back off on
  429/503 (`eugpu.check.fetch_with_retry`). Do not work around robots.txt or refused URLs (EuroHPC refuses
  filtered listing URLs to scripts).
- **Tests first** (pytest); tests never touch the network — inject `fetch` or monkeypatch
  `eugpu.check.fetch_url`.
- Public outputs are stable: the feed URL, calendar UIDs (`<route-id>-<YYYYMMDD>@hpc-gpu`) and the
  `data/awards.csv` columns must not change.

## Commands

```sh
pip install -e ".[dev]"
pytest --cov=eugpu
python -m eugpu build            # README table + calendar links + public/ (feed, subscribe page)
python -m eugpu build --check    # CI: README in sync with data
python -m eugpu check --report report.json   # compare watched pages with data/snapshots/
python -m eugpu awards           # add new EuroHPC awarded projects to data/awards.csv
python -m eugpu awards --analyse # rewrite analyses/*.md
python -m eugpu review           # keep the "Routes need a review" issue current (needs gh)
```

## Layout

- `src/eugpu/`: `routes.py`, `sources.py` (schemas), `render.py` (README), `calendar.py`, `links.py`,
  `check.py` (page snapshots), `issues.py` (GitHub issues via `gh`), `awards/` (crawler, parsers, analyses)
- `data/`: `routes.yaml`, `sources.yaml`, `snapshots/`, `awards.csv`, `awards_crawled.txt`, `org_types.csv`, `org_aliases.csv`
- `.github/workflows/`: `ci.yml`, `pages.yml` (calendar feed on GitHub Pages), `update.yml` (build
  and review issue at 06:17 UTC, backup at 18:17; Monday mornings also page check and new awards, chosen by
  `github.event.schedule`, not the date, since GitHub can start a scheduled run many hours late)
- Plan and progress: `docs/plans/`
