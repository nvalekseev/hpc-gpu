# EU GPU access: public GPU compute routes in Europe

## Overview
- A public repository that tells a European startup, SME or researcher every way to get public GPU
  compute, in plain English: who can apply, how many GPU hours, how fast, open or closed today, next
  cut-off, link.
- Problem: EuroHPC AI Factories give startups and SMEs free supercomputer time, but the routes are spread
  over many pages, change status often (Playground and Fast Lane "temporarily closed" as of 9 Dec 2026)
  and have no single plain guide or GitHub list.
- Five parts, shipped in three phases:
  1. **Routes table** (phase 1): one table of every route, generated from `data/routes.yaml`.
  2. **Cut-off calendar** (phase 1): an `.ics` feed on GitHub Pages, with a one-click "add to Google
     Calendar" link.
  3. **Daily refresh and weekly page checker** (phase 1): a GitHub Action that rolls the "next cut-off"
     column forward every day, and once a week snapshots the source pages and opens an issue with the
     diff when a page changes.
  4. **Who got the hours** (phase 2): EuroHPC awarded-project publications turned into `data/awards.csv`,
     with generated analyses (by country, organisation type, machine, Italy) that feed posts and a talk.
  5. **Claude Code skill** (phase 3): describe your project and get the routes that fit, their
     eligibility rules and an application outline.
- Phase 1 ships first, aimed at the remaining Large Scale cut-offs (twice a month until 4 Jan 2027). The
  AI for Science cut-off on 11 Dec 2026 is too close to target; it goes in the table as a past cut-off.
  At launch the calendar will hold only a few future events; it grows as new calls are announced.

## Context (from discovery)
- Repo `nvalekseev/hpc-gpu` (private, new): only `README.md` and a Python `.gitignore` with CUDA build
  artifacts. No code, no tests, no CI yet.
- Tooling: Windows dev machine with Python 3.14, git, `gh` (authenticated); CI runs on `ubuntu-latest`.
  Python is the project language.
- Facts as checked on 9 Dec 2026 (to be re-verified in Task 3 before they go in the table):
  - AI Factories Playground: entry level, access within two working days, **temporarily closed**.
  - AI Factories Fast Lane: up to 50,000 GPU hours for up to three months, **temporarily closed**.
  - AI Factories Large Scale: over 50,000 GPU hours for up to a year, continuous call with cut-offs twice a
    month until 4 January 2027; Leonardo Booster unavailable for it "due to high demand".
  - AI for Science (researchers, public bodies): cut-off 11 Dec 2026.
  - National schemes, e.g. Portugal InovIA: 1,000 GPU hours for six months.
- Constraint: **free tools only** — GitHub Actions and GitHub Pages; no paid hosting, servers or API keys.
  The checker uses no LLM.

## Development Approach
- **testing approach**: TDD — write the failing pytest tests first, then the code that makes them pass
- complete each task fully before moving to the next
- make small, focused changes
- **CRITICAL: every task MUST include new/updated tests** for code changes in that task
  - tests are not optional - they are a required part of the checklist
  - write unit tests for new functions/methods
  - write unit tests for modified functions/methods
  - add new test cases for new code paths
  - update existing test cases if behavior changes
  - tests cover both success and error scenarios
- **CRITICAL: all tests must pass before starting next task** - no exceptions
- **CRITICAL: update this plan file when scope changes during implementation**
- run tests after each change
- maintain backward compatibility of the public outputs once launched: the `.ics` URL, event UIDs and
  the CSV column names must not change, because people subscribe to and import them
- **file I/O rule (Windows dev, Linux CI)**: every text read/write uses `encoding="utf-8"` and writes use
  `newline="\n"`; the `.ics` is written with `write_bytes()` (icalendar already emits CRLF, as RFC 5545
  requires); `.gitattributes` keeps text files LF and marks `*.ics` as binary-safe `-text`

## Testing Strategy
- **unit tests**: pytest, required for every task (see Development Approach above)
- **no network in tests**: page fetching is tested against saved HTML fixtures in `tests/fixtures/`;
  the fetch function is injected so tests never hit EuroHPC
- **date-dependent logic** (next cut-off, computed "Closed") takes `today` as a parameter, so tests pin it
- **sync check in CI**: `python -m eugpu build --check` re-renders the README table using the date stamped
  inside the table markers (not the CI run date), so the check is stable across days and fails only when
  someone edits `routes.yaml` without rebuilding, or edits the README table by hand. The `.ics` is not
  committed (`public/` is gitignored), so it is covered by unit tests only
- **coverage**: `pytest-cov` in the dev extra; target ≥80% lines of `src/eugpu`
- **e2e tests**: none — there is no UI. The Google Calendar subscription and the skill are checked by
  hand (see Post-Completion)

## Progress Tracking
- mark completed items with `[x]` immediately when done
- add newly discovered tasks with ➕ prefix
- document issues/blockers with ⚠️ prefix
- update plan if implementation deviates from original scope
- keep plan in sync with actual work done

## Solution Overview
- **One source of truth**: `data/routes.yaml`, plus `data/sources.yaml` for the watched pages.
  Everything else is generated by a small Python package `eugpu` with a CLI (`python -m eugpu build`,
  `python -m eugpu check`):
  - the README table, written between `<!-- routes:start -->` and `<!-- routes:end -->` markers, with a
    `<!-- built: YYYY-MM-DD -->` stamp inside them
  - `public/cutoffs.ics`, deployed to GitHub Pages
- **Change detection by snapshot diff** (chosen approach A): `data/sources.yaml` lists each watched URL
  with a CSS selector for the part of the page that matters and the route ids it covers. The checker
  fetches each page, extracts that part, normalizes it to plain text and compares it with
  `data/snapshots/<source-id>.txt`. A change opens (or comments on) a GitHub issue with the unified diff
  and commits the new snapshot. A human then updates `routes.yaml` and closes the issue. This catches new
  routes and rewordings, not only known fields; the cost is some noise, kept down by narrow selectors.
- **Rolling dates**: "next cut-off" and a computed "Closed" (once `call_closes` has passed) depend on the
  date. A daily job re-renders the table with today's date and commits only if the table content changed;
  the stamp records that date so `--check` can reproduce it.
- **Phase 2** adds a separate dataset (`data/awards.csv`) with its own parser and analysis generator; it
  does not touch the routes pipeline. Its tasks are provisional until the Task 9 survey of formats.
- **Phase 3** adds a skill under `.claude/skills/eu-gpu-access/` that reads `data/routes.yaml` at run
  time, so it never goes stale separately from the table.
- **Key decisions**
  - YAML over CSV: eligibility text and cut-off lists need nesting and multi-line text; YAML diffs well in PRs.
  - Few deps: `pyyaml`, `pydantic`, `icalendar`, `beautifulsoup4`; dev: `pytest`, `pytest-cov`. Fetching
    uses stdlib `urllib.request`. `pdfplumber` only in phase 2 if award lists are PDFs.
  - GitHub Pages requires the repo to be **public** on a free plan. Until launch the Pages job is skipped
    on the private repo (guarded with `if`), and the `.ics` is built and tested but not served.
  - Commits made by the Action with `GITHUB_TOKEN` do not trigger other workflows. That is fine: the
    `.ics` depends only on `routes.yaml`, which humans edit, so the Pages deploy runs on their pushes.

## Technical Details

### `data/routes.yaml`
```yaml
last_reviewed: YYYY-MM-DD                 # date of the last full review of all routes
routes:
  - id: eurohpc-aif-large-scale          # stable; used in .ics UIDs — never rename
    name: AI Factories Large Scale
    provider: EuroHPC JU
    scope: EU                             # EU or ISO country code (PT, IT, ...)
    audience: [startup, sme, industry]    # enum: startup, sme, industry, academia, public
    gpu_hours: "over 50,000"              # free text for display
    duration: "up to 12 months"
    time_to_access: "<from the page>"     # e.g. "within two working days"
    cost: free                            # free | free-for-open-research | paid
    status: open                          # enum: open | closed | continuous | upcoming
    status_note: "<from the page>"        # e.g. "temporarily"; "Leonardo Booster unavailable"
    cutoffs: [YYYY-MM-DD, YYYY-MM-DD]     # PLACEHOLDERS — copy exact dates from the page; no generated rules
    cutoff_time: "<from the page>"        # optional, e.g. "17:00 CET"; shown next to the date (➕ added in Task 2)
    call_closes: YYYY-MM-DD               # optional
    machines: [<from the page>]           # optional
    url: https://...                      # where to apply / read more
    verified: YYYY-MM-DD                  # date this row was last checked against its page
```
- The route ↔ page link lives only in `sources.yaml` (`routes:` list), not here.
- Validation (pydantic): required fields, enums, `id` unique and kebab-case, `cutoffs` sorted, `url`
  is https, every route id named in `sources.yaml` exists. Warnings (printed by `build`, not errors): a
  `closed` route with future cut-offs; a route whose `verified` is more than 30 days before today.

### README table columns
`Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off | Link`
- Status word, not just an emoji (accessible, copy-pasteable), from the enum: `open` → `Open`,
  `closed` → `Closed`, `continuous` → `Continuous`, `upcoming` → `Upcoming`; `status_note` is appended in
  brackets, e.g. `Closed (temporarily)`. If `call_closes < today`, the status shows `Closed` regardless of
  the YAML value.
- Next cut-off = first date in `cutoffs` ≥ today, else `call_closes` if ≥ today, else `—`.
- Rows grouped: EU-wide first, then national schemes by country.
- Under the table: "Last reviewed: <last_reviewed>. Always confirm on the official page before applying."

### `public/cutoffs.ics`
- Calendar: `VERSION:2.0`, `PRODID:-//hpc-gpu//EU GPU access//EN`, `X-WR-CALNAME:EU GPU access cut-offs`.
- One all-day `VEVENT` per cut-off date per route: `DTSTART;VALUE=DATE`, `DTEND;VALUE=DATE` = date + 1,
  `UID = <route-id>-<YYYYMMDD>@hpc-gpu`, `DTSTAMP` = `last_reviewed` at `T000000Z` (explicit, so output is
  deterministic and RFC-valid), `SUMMARY = "<route name> cut-off"`, `DESCRIPTION` with eligibility, GPU
  hours, `cutoff_time`, and the URL; `URL` set too.
- Past events stay in the feed (calendars keep history). Because the UID includes the date, a corrected
  date shows as one event removed and one added — acceptable.
- Subscribe links in the README (form to be confirmed by hand in Task 6 before the test locks it):
  - Google: `https://calendar.google.com/calendar/r?cid=` + url-encoded
    `webcal://nvalekseev.github.io/hpc-gpu/cutoffs.ics`
  - Apple/Outlook: `webcal://nvalekseev.github.io/hpc-gpu/cutoffs.ics`
  - Raw: `https://nvalekseev.github.io/hpc-gpu/cutoffs.ics`

### `data/sources.yaml` and the checker
```yaml
sources:
  - id: eurohpc-aif-access
    url: https://...
    selector: "main article"        # CSS selector for the relevant block
    routes: [eurohpc-aif-playground, eurohpc-aif-fast-lane, eurohpc-aif-large-scale]
    ignore: ["^Last updated"]       # optional regexes for lines to drop
```
- Normalize: walk the selected node; every block-level element (`div`, `p`, `li`, `h1`–`h6`, `tr`, `dt`,
  `dd`, `section`, …) starts a new line, inline elements (`span`, `a`, `strong`, `td`) stay on the line,
  `script`/`style` are skipped; whitespace collapsed, empty lines and `ignore` matches dropped. (➕ changed
  in Task 7: the EuroHPC listing shows "Call status: Open" in `span` labels, which a `p`/`li`-only split
  would have missed.) HTML is parsed from bytes so BeautifulSoup detects the page encoding.
- Outcomes per source: `unchanged`, `changed` (diff), `new` (no snapshot yet → save, no issue),
  `selector-missing` (page layout changed), `fetch-failed` (HTTP error/timeout). The last two open an
  issue but never overwrite the snapshot.
- Baseline snapshots are created by the first manual run of the workflow on the CI runner (outcome
  `new`), not on the Windows machine, so they match what the runner sees.
- Issues: title `Source changed: <source-id>` (or `Source unreachable: …`, `Selector missing: …`), label
  `source-change`. Open issues are read with
  `gh issue list --label source-change --state open --limit 200 --json number,title` and matched by
  exact title in Python; a match gets a comment instead of a new issue. Body: URL, affected route ids,
  diff in a ```diff block truncated to 50,000 characters (GitHub's body limit is 65,536), passed with
  `--body-file`.
- HTTP: stdlib `urllib.request`, one request per source, 30 s timeout, a generic
  `User-Agent: hpc-gpu-checker` (no personal contact details), sequential with a short pause.

### Update workflow (`.github/workflows/update.yml`)
- Triggers: `schedule: cron "0 6 * * *"` (daily 06:00 UTC) + `workflow_dispatch` (input `check: true`).
- `permissions: contents: write, issues: write`; `concurrency: update` (no overlapping runs).
- Every run: checkout → setup-python → install → `python -m eugpu build` (re-renders with today, writes
  the README only if the table content changed).
- Mondays, or when run by hand: also `python -m eugpu check --report report.json` → ensure the label
  exists (`gh label create source-change --force`) → run the issue actions.
- Commit: `git config user.name "github-actions[bot]"`, `user.email
  "41898282+github-actions[bot]@users.noreply.github.com"`; if anything changed, commit,
  `git pull --rebase`, push.

### Pages workflow (`.github/workflows/pages.yml`)
- Triggers: push to `main` touching `data/routes.yaml`, `src/**` or the workflow file; `workflow_dispatch`.
- Job guarded with `if: ${{ !github.event.repository.private }}`.
- `permissions: contents: read, pages: write, id-token: write`; `environment: github-pages`;
  steps: checkout → setup-python → `python -m eugpu build` → `actions/configure-pages` →
  `actions/upload-pages-artifact` (path `public/`) → `actions/deploy-pages`.

### Phase 2: `data/awards.csv` (provisional until Task 9)
- Columns: `call, cutoff_date, project_title, pi_or_contact, organisation, org_country, org_type,
  machine, partition, gpu_hours (or node_hours), source_url`. `org_type` enum: company, sme, startup,
  university, research-centre, public, unknown.
- `org_type` comes from a hand-maintained `data/org_types.csv` (organisation → type) plus a heuristic
  fallback (e.g. "S.r.l.", "GmbH", "SAS" → company; "Università", "University" → university); unknowns are
  listed so they can be classified by hand.
- Analyses generated to `analyses/*.md` (tables, no charts in phase 2): awards by country, by org type
  per country, by machine, Italy in detail, top organisations. Each analysis states the source
  publications and date range it covers.

### Phase 3: the skill
- `.claude/skills/eu-gpu-access/SKILL.md` with frontmatter (`name`, `description`) and instructions:
  ask for project type, organisation type, country, GPU hours needed, timeline, open-science or
  commercial; read `data/routes.yaml`; list routes that fit and why, routes that do not fit and why;
  state the eligibility rules with links; draft an application outline (sections the call asks for)
  with placeholders, never invented numbers; always tell the user to confirm on the official page and
  show each route's `verified` date.
- Supporting file `.claude/skills/eu-gpu-access/application-outline.md` with the outline template per
  route type.

## What Goes Where
- **Implementation Steps** (`[ ]` checkboxes): code, data, workflows, tests and docs in this repo
- **Post-Completion** (no checkboxes): making the repo public, enabling Pages, checking the calendar
  subscription by hand, launch posts, keeping the data reviewed

## Implementation Steps

### Phase 1 — core: table, calendar, checker

### Task 1: Project scaffold and CI

**Files:**
- Create: `pyproject.toml`
- Create: `.gitattributes`
- Create: `src/eugpu/__init__.py`
- Create: `src/eugpu/__main__.py`
- Create: `tests/test_cli.py`
- Create: `.github/workflows/ci.yml`

- [x] write `tests/test_cli.py`: `python -m eugpu --help` exits 0 and lists `build` and `check`; unknown subcommand exits non-zero
- [x] create `pyproject.toml` (Python ≥3.11, deps: pyyaml, pydantic, icalendar, beautifulsoup4; dev extra: pytest, pytest-cov)
- [x] create `.gitattributes` with `* text=auto eol=lf` and `*.ics -text`
- [x] create `src/eugpu/__main__.py` with an argparse CLI with `build` and `check` stubs
- [x] create `.github/workflows/ci.yml`: on push/PR, `ubuntu-latest`, install with `pip install -e .[dev]`, run `pytest --cov=eugpu`
- [x] run tests - must pass before task 2

### Task 2: Routes and sources schemas

**Files:**
- Create: `src/eugpu/routes.py`
- Create: `src/eugpu/sources.py`
- Create: `tests/test_routes.py`
- Create: `tests/test_sources.py`
- Create: `tests/fixtures/routes_valid.yaml`
- Create: `tests/fixtures/sources_valid.yaml`
- Create: `tests/fixtures/*_invalid_*.yaml`

- [x] write tests for loading valid `routes` and `sources` files into models (all fields, optional fields absent), reading as UTF-8 (a name with "à" round-trips)
- [x] write tests for route errors: missing required field, bad `status`/`audience` enum, duplicate `id`, non-kebab-case `id`, unsorted `cutoffs`, non-https `url`
- [x] write tests for source errors: duplicate `id`, empty `selector`, a `routes` entry naming an unknown route id
- [x] write tests for warnings: `closed` route with future cut-offs; `verified` older than 30 days (pinned `today`)
- [x] implement `routes.py` (`Route`, `RoutesFile`, `load_routes`) and `sources.py` (`Source`, `load_sources(path, route_ids)`)
- [x] implement `next_cutoff(route, today)` and `display_status(route, today)`, with tests: future cut-off; only past cut-offs → `call_closes`; nothing → None; `call_closes` passed → `Closed`; each enum value maps to its word; `status_note` appended
- [x] run tests - must pass before task 3

### Task 3: Populate the routes and sources data from the official pages

**Files:**
- Create: `data/routes.yaml`
- Create: `data/sources.yaml`
- Create: `tests/test_data.py`

- [x] write `tests/test_data.py`: the real `data/routes.yaml` and `data/sources.yaml` load without errors, every route has a `url`, every route appears in at least one source
- [x] re-check each fact on the EuroHPC, AI Factory, LUMI and national pages on the day of writing; enter AI Factories Playground, Fast Lane, Large Scale, AI for Science and other open EuroHPC calls, with exact cut-off dates and times copied from the pages (no guessed dates); set each row's `verified`
- [x] add national schemes found (start with Portugal InovIA; add others only with an official page to cite); add a "not yet covered" note listing countries checked with no scheme found
- [x] create `data/sources.yaml` with one entry per watched page and a narrow CSS selector for each, checked against the live page
- [x] set `last_reviewed` to the review date
- [x] ➕ added optional `eligibility` field (free text shown in "Who can apply") for conditions the audience enum cannot express
- [x] ➕ added routes beyond the original list: EuroHPC Development, Benchmark, Regular, Extreme Scale; Italy IT4LIA and ISCRA
- ⚠️ 9 Dec 2026 check: the official Playground and Fast Lane pages and the EuroHPC portal show both as **Open** (with several GPU systems unavailable due to demand), not "temporarily closed" as in the original brief; the table follows the official pages
- ⚠️ Large Scale: the page now says Leonardo Booster **and LUMI-G** are unavailable for new allocations
- ⚠️ Development/Benchmark pages list cut-offs only to 1 Dec 2026 while the portal shows a later one; no date was guessed
- ⚠️ the EuroHPC user portal is a JavaScript app and cannot be watched with plain HTTP; the checker watches the static call pages
- [x] run tests - must pass before task 4

### Task 4: README table generator

**Files:**
- Create: `src/eugpu/render.py`
- Create: `tests/test_render.py`
- Modify: `src/eugpu/__main__.py`
- Modify: `README.md`
- Modify: `.github/workflows/ci.yml`

- [x] write tests for `render_table(routes, today)`: column order, grouping (EU first, then by country), status words from `display_status`, next cut-off with a pinned `today`, `—` when none, pipe characters escaped, "Last reviewed" line, `built:` stamp equals `today`
- [x] write tests for `replace_between_markers(text, table)`: replaces only between markers; error when markers are missing or duplicated; `read_stamp(text)` returns the stamped date
- [x] write tests for build behaviour: README rewritten only when the table content (ignoring the stamp) changed; `--check` renders with the stamped date and passes on an unchanged README even when run on a later day; `--check` fails after a `routes.yaml` edit; output contains no `\r`
- [x] implement `render.py` and wire `python -m eugpu build` (writes README with LF, UTF-8) and `build --check` (exit non-zero if out of date)
- [x] rewrite `README.md`: one-paragraph intro, markers with the generated table, how to contribute a route (edit YAML, run build)
- [x] add `python -m eugpu build --check` to `ci.yml`
- [x] ➕ the separate Link column became a link on the route name (narrower table); one sub-table per scope (EU-wide, then countries); "Any time" shown for open routes that never had cut-offs; "(call closes)" when the next date is `call_closes`
- [x] run tests - must pass before task 5

### Task 5: Cut-off calendar feed

**Files:**
- Create: `src/eugpu/calendar.py`
- Create: `tests/test_calendar.py`
- Modify: `src/eugpu/__main__.py`
- Modify: `.gitignore`

- [x] write tests for `build_calendar(routes_file)`: `VERSION`, `PRODID`, calendar name; one all-day event per cut-off with `DTSTART`/`DTEND` (date + 1), stable UID format, `DTSTAMP` present and equal to `last_reviewed` at 00:00 UTC, SUMMARY/DESCRIPTION/URL contents; routes without cut-offs produce no events
- [x] write test that the output parses back with `icalendar` and is byte-identical across two runs
- [x] implement `calendar.py` (all properties set explicitly, no auto-added timestamps); `python -m eugpu build` also writes `public/cutoffs.ics` with `write_bytes()`
- [x] add `public/` to `.gitignore` (built in CI, not committed)
- [x] ➕ `call_closes` also becomes an event (UID `<route-id>-closes-<YYYYMMDD>@hpc-gpu`) when it is not already a cut-off; calendar also sets `CALSCALE` and `X-PUBLISHED-TTL`
- [x] run tests - must pass before task 6

### Task 6: Publish the feed on GitHub Pages

**Files:**
- Create: `.github/workflows/pages.yml`
- Create: `src/eugpu/links.py`
- Create: `tests/test_links.py`
- Modify: `README.md`

- [ ] ⚠️ confirm by hand which Google Calendar subscribe URL form opens the "add calendar" dialog — needs a signed-in Google account and a live feed; deferred until the repo is public. Implemented with `r?cid=` + url-encoded `webcal://` link; change `links.py` and its test if the check fails
- [x] write tests for `subscribe_links(feed_url)`: Google link in the confirmed form with the feed URL correctly url-encoded; `webcal://` link; raw https link
- [x] implement `links.py`; `build` renders an "Add the cut-offs to your calendar" README section between its own markers
- [x] create `pages.yml` as described in Technical Details (private-repo guard, Pages permissions, environment, configure/upload/deploy)
- [x] run tests - must pass before task 7

### Task 7: Page checker core

**Files:**
- Create: `src/eugpu/check.py`
- Create: `tests/test_check.py`
- Create: `tests/fixtures/pages/*.html`

- [x] save HTML fixtures: an original page, the same page with a status change, a cosmetic-only change (whitespace, ignored "last updated" line), and a page where the selector no longer matches
- [x] write tests for `normalize(html, selector, ignore)`: one line per block element, whitespace collapse, ignore patterns, `SelectorMissing` raised
- [x] write tests for `check_source(source, fetch, snapshot_dir)` for each outcome: `unchanged`, `changed` (with diff), `new`, `selector-missing`, `fetch-failed` (fetch raises) — snapshots written (UTF-8, LF) only for `changed` and `new`
- [x] write test for the JSON report shape (source id, url, outcome, affected routes, diff truncated to 50,000 characters)
- [x] implement `check.py`; `python -m eugpu check --report report.json` uses a `urllib.request` fetcher with 30 s timeout and generic User-Agent
- [x] create an empty `data/snapshots/.gitkeep` (baselines come from the first CI run in Task 8)
- [x] run tests - must pass before task 8

### Task 8: Daily update workflow with weekly page check

**Files:**
- Create: `src/eugpu/issues.py`
- Create: `tests/test_issues.py`
- Create: `.github/workflows/update.yml`

- [x] write tests for `issue_actions(report, open_issues)`: new issue for a change; comment when an open issue has the exact same title; issues for `selector-missing`/`fetch-failed`; nothing for `unchanged`/`new`; body contains URL, routes and a diff block and stays under 65,536 characters
- [x] implement `issues.py` producing a list of actions, and a thin runner that lists open issues with `gh issue list --json` and executes actions with `gh issue create/comment --body-file` (the `gh` calls isolated in one function, not unit-tested)
- [x] create `update.yml` as described in Technical Details: daily build, check on Mondays or manual runs, label created before any issue, bot identity, concurrency, `git pull --rebase` before push
- [x] ➕ live run found EuroHPC rate-limits (HTTP 429): pause raised to 3 s and `fetch_with_retry` retries 429/503 up to 3 times (Retry-After, capped at 60 s), with tests
- [ ] ⚠️ needs the branch merged to `main` first (scheduled and manual runs use the default branch): run the workflow once by hand: it creates the baseline snapshots (`new`) and opens no issues; run it a second time and confirm all sources report `unchanged`
- [ ] run tests - must pass before task 9

### Phase 2 — who got the hours

### Task 9: Survey the awarded-project publications

**Files:**
- Create: `docs/awards-sources.md`
- Create: `tests/fixtures/awards/` (small samples of each format)

- [x] find every EuroHPC publication of awarded projects (AI Factories modes, Regular/Extreme Scale, AI for Science) and list each with URL, format (HTML table, PDF, XLSX), date range and fields available, in `docs/awards-sources.md`
- [x] save a small sample of each format as test fixtures
- [x] decide which fields map to the `awards.csv` columns and note gaps (e.g. no country given → derive from organisation)
- [x] ⚠️ rewrite Tasks 10–11 below to match the formats and fields found before starting them
- [x] no code in this task; nothing to test beyond fixtures being committed

### Task 10: Awards crawler, parsers and dataset

(➕ rewritten after the Task 9 survey: see `docs/awards-sources.md`.)

**Files:**
- Create: `src/eugpu/awards/__init__.py`
- Create: `src/eugpu/awards/parse.py`
- Create: `src/eugpu/awards/orgs.py`
- Create: `src/eugpu/awards/dataset.py`
- Create: `data/org_types.csv`
- Create: `data/awards.csv`
- Create: `tests/test_awards_parse.py`
- Create: `tests/test_awards_orgs.py`
- Create: `tests/test_awards_dataset.py`

- [ ] write tests for `parse_listing(html)` (project URLs and titles, last page number) against `listing_page0.html`
- [ ] write tests for `parse_project(html)` against the three project fixtures: amount parsed from `80000` / `100 000` / `13,000,000`, unit, partition normalised, allocation period, PI / organisation / country for both accordion label forms, country normalised (`Türkiye` → `Turkey`)
- [ ] write tests for `parse_feed(xml)`: access mode, call cut-off, country, partition, domain, sectors per link
- [ ] write tests for `classify_org(name, overrides)`: override wins, legal-form heuristics (S.r.l., S.p.A., GmbH, SAS, Ltd, B.V., …) → company, "Universit…" → university, research-centre words, unknown otherwise
- [ ] write tests for `merge(existing_rows, new_rows, feed)`: existing rows kept, new projects added, feed fills empty mode/cut-off/sectors without overwriting, output sorted by URL and deterministic
- [ ] implement the modules; `python -m eugpu awards` crawls listing pages, fetches only project pages not yet in `data/awards.csv` (polite: `fetch_with_retry`, 3 s pause), reads the feed, writes `data/awards.csv` (UTF-8, LF) and prints unclassified organisations
- [ ] run the first full crawl and commit `data/awards.csv`; classify the most frequent unknown organisations by hand in `data/org_types.csv`
- [ ] run tests - must pass before task 11

### Task 11: Awards analyses

**Files:**
- Create: `src/eugpu/awards/analyse.py`
- Create: `tests/test_awards_analyse.py`
- Create: `analyses/*.md`

- [ ] write tests for the aggregations on a small fixture CSV: projects and resources by country (resources per unit, never summed across units), by org type within a country, by partition, top organisations; Italy detail table
- [ ] implement `analyse.py`; `python -m eugpu awards --analyse` writes `analyses/by-country.md`, `analyses/by-partition.md`, `analyses/italy.md`, `analyses/top-organisations.md`, each stating sources, date of the crawl, and the coverage caveat (peer-reviewed modes only; access mode known only for awards seen in the feed)
- [ ] add a "Who got the hours" section to the README linking the dataset and analyses
- [ ] run tests - must pass before task 12

### Phase 3: the skill
- `.claude/skills/eu-gpu-access/SKILL.md` with frontmatter (`name`, `description`) and instructions:
  ask for project type, organisation type, country, GPU hours needed, timeline, open-science or
  commercial; read `data/routes.yaml`; list routes that fit and why, routes that do not fit and why;
  state the eligibility rules with links; draft an application outline (sections the call asks for)
  with placeholders, never invented numbers; always tell the user to confirm on the official page and
  show each route's `verified` date.
- Supporting file `.claude/skills/eu-gpu-access/application-outline.md` with the outline template per
  route type.

## What Goes Where
- **Implementation Steps** (`[ ]` checkboxes): code, data, workflows, tests and docs in this repo
- **Post-Completion** (no checkboxes): making the repo public, enabling Pages, checking the calendar
  subscription by hand, launch posts, keeping the data reviewed

## Implementation Steps

### Phase 1 — core: table, calendar, checker

### Task 1: Project scaffold and CI

**Files:**
- Create: `pyproject.toml`
- Create: `.gitattributes`
- Create: `src/eugpu/__init__.py`
- Create: `src/eugpu/__main__.py`
- Create: `tests/test_cli.py`
- Create: `.github/workflows/ci.yml`

- [x] write `tests/test_cli.py`: `python -m eugpu --help` exits 0 and lists `build` and `check`; unknown subcommand exits non-zero
- [x] create `pyproject.toml` (Python ≥3.11, deps: pyyaml, pydantic, icalendar, beautifulsoup4; dev extra: pytest, pytest-cov)
- [x] create `.gitattributes` with `* text=auto eol=lf` and `*.ics -text`
- [x] create `src/eugpu/__main__.py` with an argparse CLI with `build` and `check` stubs
- [x] create `.github/workflows/ci.yml`: on push/PR, `ubuntu-latest`, install with `pip install -e .[dev]`, run `pytest --cov=eugpu`
- [x] run tests - must pass before task 2

### Task 2: Routes and sources schemas

**Files:**
- Create: `src/eugpu/routes.py`
- Create: `src/eugpu/sources.py`
- Create: `tests/test_routes.py`
- Create: `tests/test_sources.py`
- Create: `tests/fixtures/routes_valid.yaml`
- Create: `tests/fixtures/sources_valid.yaml`
- Create: `tests/fixtures/*_invalid_*.yaml`

- [x] write tests for loading valid `routes` and `sources` files into models (all fields, optional fields absent), reading as UTF-8 (a name with "à" round-trips)
- [x] write tests for route errors: missing required field, bad `status`/`audience` enum, duplicate `id`, non-kebab-case `id`, unsorted `cutoffs`, non-https `url`
- [x] write tests for source errors: duplicate `id`, empty `selector`, a `routes` entry naming an unknown route id
- [x] write tests for warnings: `closed` route with future cut-offs; `verified` older than 30 days (pinned `today`)
- [x] implement `routes.py` (`Route`, `RoutesFile`, `load_routes`) and `sources.py` (`Source`, `load_sources(path, route_ids)`)
- [x] implement `next_cutoff(route, today)` and `display_status(route, today)`, with tests: future cut-off; only past cut-offs → `call_closes`; nothing → None; `call_closes` passed → `Closed`; each enum value maps to its word; `status_note` appended
- [x] run tests - must pass before task 3

### Task 3: Populate the routes and sources data from the official pages

**Files:**
- Create: `data/routes.yaml`
- Create: `data/sources.yaml`
- Create: `tests/test_data.py`

- [x] write `tests/test_data.py`: the real `data/routes.yaml` and `data/sources.yaml` load without errors, every route has a `url`, every route appears in at least one source
- [x] re-check each fact on the EuroHPC, AI Factory, LUMI and national pages on the day of writing; enter AI Factories Playground, Fast Lane, Large Scale, AI for Science and other open EuroHPC calls, with exact cut-off dates and times copied from the pages (no guessed dates); set each row's `verified`
- [x] add national schemes found (start with Portugal InovIA; add others only with an official page to cite); add a "not yet covered" note listing countries checked with no scheme found
- [x] create `data/sources.yaml` with one entry per watched page and a narrow CSS selector for each, checked against the live page
- [x] set `last_reviewed` to the review date
- [x] ➕ added optional `eligibility` field (free text shown in "Who can apply") for conditions the audience enum cannot express
- [x] ➕ added routes beyond the original list: EuroHPC Development, Benchmark, Regular, Extreme Scale; Italy IT4LIA and ISCRA
- ⚠️ 9 Dec 2026 check: the official Playground and Fast Lane pages and the EuroHPC portal show both as **Open** (with several GPU systems unavailable due to demand), not "temporarily closed" as in the original brief; the table follows the official pages
- ⚠️ Large Scale: the page now says Leonardo Booster **and LUMI-G** are unavailable for new allocations
- ⚠️ Development/Benchmark pages list cut-offs only to 1 Dec 2026 while the portal shows a later one; no date was guessed
- ⚠️ the EuroHPC user portal is a JavaScript app and cannot be watched with plain HTTP; the checker watches the static call pages
- [x] run tests - must pass before task 4

### Task 4: README table generator

**Files:**
- Create: `src/eugpu/render.py`
- Create: `tests/test_render.py`
- Modify: `src/eugpu/__main__.py`
- Modify: `README.md`
- Modify: `.github/workflows/ci.yml`

- [x] write tests for `render_table(routes, today)`: column order, grouping (EU first, then by country), status words from `display_status`, next cut-off with a pinned `today`, `—` when none, pipe characters escaped, "Last reviewed" line, `built:` stamp equals `today`
- [x] write tests for `replace_between_markers(text, table)`: replaces only between markers; error when markers are missing or duplicated; `read_stamp(text)` returns the stamped date
- [x] write tests for build behaviour: README rewritten only when the table content (ignoring the stamp) changed; `--check` renders with the stamped date and passes on an unchanged README even when run on a later day; `--check` fails after a `routes.yaml` edit; output contains no `\r`
- [x] implement `render.py` and wire `python -m eugpu build` (writes README with LF, UTF-8) and `build --check` (exit non-zero if out of date)
- [x] rewrite `README.md`: one-paragraph intro, markers with the generated table, how to contribute a route (edit YAML, run build)
- [x] add `python -m eugpu build --check` to `ci.yml`
- [x] ➕ the separate Link column became a link on the route name (narrower table); one sub-table per scope (EU-wide, then countries); "Any time" shown for open routes that never had cut-offs; "(call closes)" when the next date is `call_closes`
- [x] run tests - must pass before task 5

### Task 5: Cut-off calendar feed

**Files:**
- Create: `src/eugpu/calendar.py`
- Create: `tests/test_calendar.py`
- Modify: `src/eugpu/__main__.py`
- Modify: `.gitignore`

- [x] write tests for `build_calendar(routes_file)`: `VERSION`, `PRODID`, calendar name; one all-day event per cut-off with `DTSTART`/`DTEND` (date + 1), stable UID format, `DTSTAMP` present and equal to `last_reviewed` at 00:00 UTC, SUMMARY/DESCRIPTION/URL contents; routes without cut-offs produce no events
- [x] write test that the output parses back with `icalendar` and is byte-identical across two runs
- [x] implement `calendar.py` (all properties set explicitly, no auto-added timestamps); `python -m eugpu build` also writes `public/cutoffs.ics` with `write_bytes()`
- [x] add `public/` to `.gitignore` (built in CI, not committed)
- [x] ➕ `call_closes` also becomes an event (UID `<route-id>-closes-<YYYYMMDD>@hpc-gpu`) when it is not already a cut-off; calendar also sets `CALSCALE` and `X-PUBLISHED-TTL`
- [x] run tests - must pass before task 6

### Task 6: Publish the feed on GitHub Pages

**Files:**
- Create: `.github/workflows/pages.yml`
- Create: `src/eugpu/links.py`
- Create: `tests/test_links.py`
- Modify: `README.md`

- [ ] ⚠️ confirm by hand which Google Calendar subscribe URL form opens the "add calendar" dialog — needs a signed-in Google account and a live feed; deferred until the repo is public. Implemented with `r?cid=` + url-encoded `webcal://` link; change `links.py` and its test if the check fails
- [x] write tests for `subscribe_links(feed_url)`: Google link in the confirmed form with the feed URL correctly url-encoded; `webcal://` link; raw https link
- [x] implement `links.py`; `build` renders an "Add the cut-offs to your calendar" README section between its own markers
- [x] create `pages.yml` as described in Technical Details (private-repo guard, Pages permissions, environment, configure/upload/deploy)
- [x] run tests - must pass before task 7

### Task 7: Page checker core

**Files:**
- Create: `src/eugpu/check.py`
- Create: `tests/test_check.py`
- Create: `tests/fixtures/pages/*.html`

- [x] save HTML fixtures: an original page, the same page with a status change, a cosmetic-only change (whitespace, ignored "last updated" line), and a page where the selector no longer matches
- [x] write tests for `normalize(html, selector, ignore)`: one line per block element, whitespace collapse, ignore patterns, `SelectorMissing` raised
- [x] write tests for `check_source(source, fetch, snapshot_dir)` for each outcome: `unchanged`, `changed` (with diff), `new`, `selector-missing`, `fetch-failed` (fetch raises) — snapshots written (UTF-8, LF) only for `changed` and `new`
- [x] write test for the JSON report shape (source id, url, outcome, affected routes, diff truncated to 50,000 characters)
- [x] implement `check.py`; `python -m eugpu check --report report.json` uses a `urllib.request` fetcher with 30 s timeout and generic User-Agent
- [x] create an empty `data/snapshots/.gitkeep` (baselines come from the first CI run in Task 8)
- [x] run tests - must pass before task 8

### Task 8: Daily update workflow with weekly page check

**Files:**
- Create: `src/eugpu/issues.py`
- Create: `tests/test_issues.py`
- Create: `.github/workflows/update.yml`

- [x] write tests for `issue_actions(report, open_issues)`: new issue for a change; comment when an open issue has the exact same title; issues for `selector-missing`/`fetch-failed`; nothing for `unchanged`/`new`; body contains URL, routes and a diff block and stays under 65,536 characters
- [x] implement `issues.py` producing a list of actions, and a thin runner that lists open issues with `gh issue list --json` and executes actions with `gh issue create/comment --body-file` (the `gh` calls isolated in one function, not unit-tested)
- [x] create `update.yml` as described in Technical Details: daily build, check on Mondays or manual runs, label created before any issue, bot identity, concurrency, `git pull --rebase` before push
- [x] ➕ live run found EuroHPC rate-limits (HTTP 429): pause raised to 3 s and `fetch_with_retry` retries 429/503 up to 3 times (Retry-After, capped at 60 s), with tests
- [ ] ⚠️ needs the branch merged to `main` first (scheduled and manual runs use the default branch): run the workflow once by hand: it creates the baseline snapshots (`new`) and opens no issues; run it a second time and confirm all sources report `unchanged`
- [ ] run tests - must pass before task 9

### Phase 2 — who got the hours

### Task 9: Survey the awarded-project publications

**Files:**
- Create: `docs/awards-sources.md`
- Create: `tests/fixtures/awards/` (small samples of each format)

- [ ] find every EuroHPC publication of awarded projects (AI Factories modes, Regular/Extreme Scale, AI for Science) and list each with URL, format (HTML table, PDF, XLSX), date range and fields available, in `docs/awards-sources.md`
- [ ] save a small sample of each format as test fixtures
- [ ] decide which fields map to the `awards.csv` columns and note gaps (e.g. no country given → derive from organisation)
- [ ] ⚠️ rewrite Tasks 10–11 below to match the formats and fields found before starting them
- [ ] no code in this task; nothing to test beyond fixtures being committed

### Task 10: Awards parser and dataset

**Files:**
- Create: `src/eugpu/awards/parse.py`
- Create: `src/eugpu/awards/orgs.py`
- Create: `data/org_types.csv`
- Create: `data/awards.csv`
- Create: `tests/test_awards_parse.py`
- Create: `tests/test_awards_orgs.py`

- [ ] write tests for each format parser against the Task 9 fixtures (row count, field values, numbers parsed from "1,000"/"1.000", missing fields → empty)
- [ ] write tests for `classify_org(name, overrides)`: override wins, legal-form heuristics per country, unknown otherwise
- [ ] implement the parsers and `orgs.py`; add `python -m eugpu awards` to download the sources and write `data/awards.csv` (sorted, deterministic, UTF-8) plus a list of unclassified organisations
- [ ] classify the top unknown organisations by hand in `data/org_types.csv`
- [ ] write test that `data/awards.csv` has the documented columns and no duplicate rows
- [ ] run tests - must pass before task 11

### Task 11: Awards analyses

**Files:**
- Create: `src/eugpu/awards/analyse.py`
- Create: `tests/test_awards_analyse.py`
- Create: `analyses/*.md`

- [ ] write tests for the aggregations on a small fixture CSV: by country, by org type within a country, by machine, top organisations; GPU hours summed and counts both shown
- [ ] implement `analyse.py`; `python -m eugpu awards --analyse` writes `analyses/by-country.md`, `analyses/by-machine.md`, `analyses/italy.md`, `analyses/top-organisations.md`, each stating sources and date range
- [ ] add a "Who got the hours" section to the README linking the dataset and analyses
- [ ] run tests - must pass before task 12

### Phase 3 — the skill

### Task 12: Claude Code skill `eu-gpu-access`

**Files:**
- Create: `.claude/skills/eu-gpu-access/SKILL.md`
- Create: `.claude/skills/eu-gpu-access/application-outline.md`
- Create: `tests/test_skill.py`

- [ ] write `tests/test_skill.py`: frontmatter parses with `name` and `description`; every file path the skill mentions exists; every route id it mentions exists in `routes.yaml`
- [ ] write `SKILL.md`: questions to ask, how to read `data/routes.yaml`, fit/no-fit reasoning, eligibility with links, outline drafting with placeholders only, the "confirm on the official page" reminder with each route's `verified` date
- [ ] write `application-outline.md` with an outline per route type (Playground, Fast Lane, Large Scale, AI for Science, national)
- [ ] add a README section on using the skill (clone the repo and run Claude Code in it, or copy the folder to `~/.claude/skills/`)
- [ ] run tests - must pass before task 13

### Task 13: Verify acceptance criteria
- [ ] verify all five parts from Overview are implemented
- [ ] verify edge cases: no future cut-offs, closed route with dates, `call_closes` passed, page unreachable, selector missing, duplicate issue avoided, `--check` stable on a later day
- [ ] run full test suite: `pytest --cov=eugpu` (≥80% lines)
- [ ] run `python -m eugpu build --check` and confirm the README is in sync

### Task 14: [Final] Update documentation
- [ ] update README.md: sections for the table, calendar, who got the hours, the skill, how the daily and weekly jobs work, how to contribute
- [ ] create CLAUDE.md with the data-first rule (edit `routes.yaml`, never the README table), the UTF-8/LF file rule, test and build commands
- [ ] move this plan to `docs/plans/completed/`

## Post-Completion
*Items requiring manual intervention or external systems - no checkboxes, informational only*

**Manual verification**:
- after Pages is live, subscribe to the feed in Google Calendar with the README link and in Apple
  Calendar with the `webcal://` link; check event titles, dates and descriptions. Google refreshes
  subscribed feeds on its own schedule (hours to a day) and ignores refresh hints, so changes are not
  instant
- read the rendered README table on GitHub on desktop and mobile
- try the skill on three cases: an Italian startup fine-tuning a 7B model, a university group with an
  open-science project, a Portuguese SME; check every answer against the official pages

**External system updates**:
- make the repo public before launch (GitHub Pages on a free plan needs a public repo), then enable
  Pages with source "GitHub Actions" in the repo settings and run `pages.yml` once by hand
- GitHub disables scheduled workflows in public repos after 60 days without repository activity; watch
  for the "workflow disabled" email and re-enable it, or keep the repo active
- spend about ten minutes a week on `source-change` issues: update `routes.yaml`, set the row's
  `verified` and `last_reviewed`, close the issue
- launch: announce the table and calendar first (before the 4 Jan 2027 Large Scale cut-off), then one
  post per analysis from phase 2, building towards the "Who got Europe's GPUs in 2026" talk
