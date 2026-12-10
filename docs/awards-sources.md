# Where EuroHPC publishes who got the hours

Surveyed on 9 December 2026.

## What is published

EuroHPC lists awarded projects at
[eurohpc-ju.europa.eu/results/awarded-projects_en](https://www.eurohpc-ju.europa.eu/results/awarded-projects_en):
497 entries on that day (496 projects: one award is published twice), 10 per page, `?page=0` to `?page=49`.

The listing covers these access modes only:

- AI & Data Intensive Applications Access (closed predecessor of the AI Factories calls)
- AI for Science and Collaborative EU Projects
- AI Large Scale Access
- Extreme Scale Access
- Regular Access

**Not published:** Playground, Fast Lane, Development and Benchmark awards. Any analysis of "who got the
hours" covers the peer-reviewed modes only, and must say so.

## Three sources, three kinds of fields

| Source | URL | Format | Fields |
|---|---|---|---|
| Listing pages | `/results/awarded-projects_en?page=N` | HTML, `.ecl-content-item` blocks | title, project URL, one-line summary |
| Project pages | one per project, e.g. `/diva-discrete-verifier-guided-search-unified-multimodal-diffusion_en` | HTML | awarded resources with unit, system partition, allocation period, PI / organisation / country |
| RSS feed | `/node/350/rss_en` | RSS 2.0 | title, link, publication date, and `<category domain="…">` for **Access Mode, Call Cut-Off, Country, System Partition, Domain, Year, AI factory sectors** |

### Project pages

- Facts are in `.ecl-fact-figures__value` blocks: a value followed by a
  `.ecl-fact-figures__title` label:
  - `Awarded Resources (in node hours)`, `(in core hours)` or `(in GPU hours)`: the unit varies by mode
    and by year. Amounts are written `80000`, `100 000` or `13,000,000`.
  - `System Partition`, e.g. `MareNostrum5 ACC` (the feed writes `MareNostrum 5 ACC`).
  - `Allocation Period`, e.g. `December 2025 - June 2026`, `August 2026 - 12 months`,
    `1 July 2022 - 30 June 2023`.
- People and organisations are in an accordion (`details.ecl-accordion__item`), whose `summary` is the
  label:
  - `Principal Investigator, Company and Country` → `PI name, Organisation , Country`
  - `Country and Research Team Institutions` → `Organisation , Country` (no PI)
- Country names differ from the feed (`Türkiye` on the page, `Turkey` in the feed).
- Access mode and call cut-off are **not** on project pages.

### RSS feed

- The latest 30 awards only; `?page=1` returns the same 30. Good for keeping the dataset current, not for
  the history.

### Filtered listing URLs are refused

The listing's filters (`?f[0]=access_mode_access_mode:162`, etc.) return
"403 – Disallowed by robots.txt" to scripts. We do not work around this. Consequence: access mode, call
cut-off and AI sectors are known only for awards that were in the feed when it was read. The dataset is
built so the feed is read on every run (Mondays, from `.github/workflows/update.yml`), so these fields fill
in for new awards from now on.

## Mapping to `data/awards.csv`

| Column | From |
|---|---|
| `url` (key), `title` | listing |
| `resources`, `resource_unit` | project page, `Awarded`/`Allocated Resources (in …)`; one amount per system (`42,500 / 49,000`) is added up |
| `partition` | project page; one spelling per system (`MN5 ACC` → `MareNostrum 5 ACC`), several systems joined with ` / ` |
| `allocation_period` | project page, verbatim |
| `pi` | project page, when the label names a Principal Investigator |
| `organisation`, `country` | project page; country normalised to English short names (`Turkey`); other spellings of an organisation mapped by `data/org_aliases.csv`; the first of several institutions leads, the rest go to `other_organisations` |
| `org_type` | `data/org_types.csv` override, else name words (university, research), else legal form (GmbH, S.p.A.), else `unknown` |
| `access_mode`, `call_cut_off`, `domain`, `sectors` | RSS feed when available, matched on the full page path, else empty |

Gaps: no access mode for most historical awards; resources are in three different units, so totals are
always reported per unit, never summed across units; node hours are split into GPU and CPU partitions. An award published twice (`<slug>_en` and
`<slug>-0_en`, same title, system, amount and PI) is kept once.

## Politeness

- Respect robots.txt and the site's refusal of filtered URLs.
- Generic `User-Agent: hpc-gpu-checker`, 6 s between requests (`--pause`), back off on 429/503 and network
  errors; a page that still fails is retried once after 2 minutes, then skipped until the next run.
- About 550 requests for a full crawl (50 listing pages + ~500 project pages); later runs fetch only
  projects not yet in `data/awards.csv`. `data/awards_crawled.txt` holds the date of the last crawl.

## Known anomalies in the source

Kept as published, because the dataset copies EuroHPC and does not correct it:

- *Scandinavian Language Models* (`scandinavian-language-models_en`) lists 50,000,000 node hours on
  Leonardo Booster, more than the whole partition delivers in a year. Probably a unit or typing error on
  the page; it dominates node-hour totals for Sweden and Leonardo Booster.
- 13 project pages give no awarded amount; their `resources` cell is empty.
