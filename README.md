# EU GPU access

Every way to get public GPU compute in Europe, in one table: who can apply, how many GPU hours, how
fast, whether it is open today, and the next cut-off. Most routes are free for startups, SMEs and
researchers. The table is rebuilt every day from [`data/routes.yaml`](data/routes.yaml), and a weekly job
checks the official pages for changes.

## Routes

<!-- routes:start -->
<!-- built: 2026-12-10 -->

### EU-wide

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [AI Factories Playground](https://eurohpc-ju.europa.eu/playground-access-ai-factories_en) | Industry users, new or entry level; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | small allocations (per-system limits on the call page) | 1, 2 or 3 months | within 2 working days | Open (MareNostrum 5 ACC, MeluXina GPU, Discoverer GPU and JUPITER Booster unavailable due to demand) | Any time |
| [AI Factories Fast Lane](https://eurohpc-ju.europa.eu/fast-lane-access-ai-factories_en) | Industry users familiar with HPC; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | up to 50,000 | 1, 2 or 3 months | within 4 working days | Open (MareNostrum 5 ACC, JUPITER Booster, Arrhenius GPU, MeluXina GPU and Discoverer GPU unavailable due to demand) | Any time |
| [AI Factories Large Scale](https://eurohpc-ju.europa.eu/large-scale-access-ai-factories_en) | Industry users with high-impact AI work; peer reviewed; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | over 50,000 | 3, 6 or 12 months | within 10 working days of the cut-off | Open (Leonardo Booster and LUMI-G unavailable for new allocations) | 2026-12-15 10:00 CET |
| [AI for Science and Collaborative EU Projects](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-ai-science-and-collaborative-eu-projects_en) | Scientific and public-sector users; industry only within EU-funded R&I projects (e.g. Horizon Europe, Digital Europe) | node hours, per-system limits on the call page | 6 months | within 1 month of the cut-off | Open | 2026-12-11 10:00 CET |
| [EuroHPC Development Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-development-access_en) | Code, algorithm and AI-method development before applying for Regular or Extreme Scale | small number of node hours | 1 year | up to 2-3 weeks after submission | Open (monthly cut-offs; first come, first served within the monthly quota) | Not yet published |
| [EuroHPC Benchmark Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-benchmark-access_en) | Scalability tests and AI application tests ahead of a Regular or Extreme Scale proposal | limited number of node hours | up to 3 months | up to 2-3 weeks after submission | Open (monthly cut-offs; first come, first served within the monthly quota) | Not yet published |
| [EuroHPC Regular Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-regular-access-mode_en) | All fields of science, industry and public sector; separate scientific, industry and public administration tracks | large allocations in node hours | 1 year | about 4 months after the cut-off | Open (continuously open; cut-offs announced on the call page) | Not yet published |
| [EuroHPC Extreme Scale Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-extreme-scale-access-mode_en) | High-impact research needing extremely large allocations; scientific, industry and public administration tracks | extremely large allocations in node hours | 1 year | up to 6 months after the cut-off | Open (continuously open; cut-offs announced on the call page) | Not yet published |

### Italy

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [IT4LIA AI Factory call (startups and MSMEs)](https://it4lia-aifactory.eu/call-for-access-to-it4lia-ai-factory-services/) | Startups and MSMEs; a company based outside Italy needs an operational unit in Italy; free, granted as State aid (GBER or De Minimis) | TRY 1,500; MEDIUM 10,000; LARGE 30,000 to 155,000 GPU hours | TRY 3, MEDIUM 6, LARGE 12 months | TRY and MEDIUM first come, first served | Open (applications since 16 Nov 2026, no closing date; LARGE evaluated monthly) | 2027-01-07 12:00 (time zone not stated) |
| [ISCRA Class B and D calls](https://www.hpc.cineca.it/hpc-access/access-cineca-resources/iscra-projects/iscra-call-calendar/) | Researchers affiliated to an Italian research organisation; PI at an Italian institution | depends on project class (sizes on the Cineca ISCRA pages) | depends on project class | accounts six months after the call deadline | Open (call open 7 Dec 2026 to 21 Jan 2027; next call 24 May to 18 Jun 2027) | 2027-01-21 23:59 (time zone not stated) |
| [ISCRA Class C (monthly)](https://www.hpc.cineca.it/hpc-access/access-cineca-resources/iscra-projects/iscra-call-calendar/) | Researchers affiliated to an Italian research organisation; PI at an Italian institution | Class C size (on the Cineca ISCRA pages) | depends on project class | within 45 days of the cut-off | Open (continuous submission; cut-off on the 15th of each month except August and December) | 2027-01-15 |

### Portugal

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [InovIA vouchers](https://www.fct.pt/en/financiamento/programas-de-financiamento/computacao/inovia-vouchers-para-inovacao/) | Startups, SMEs and public or private entities in Portugal; pre-commercial innovation projects, non-profit purposes only; at least 50% of vouchers for startups and SMEs | 1,000 (plus 50,000 CPU core hours and 1 TB storage) | 6 months, can be extended after evaluation | validation within 5 business days; start within 3 months of approval | Open (first come, first served) | 2026-12-31 (call closes) |

Last reviewed: 2026-12-09. Always confirm on the official page before applying.
<!-- routes:end -->

## Add the cut-offs to your calendar

<!-- calendar:start -->
Every cut-off and closing date in the table, as a calendar that updates itself:

- [Add to Google Calendar](https://calendar.google.com/calendar/r?cid=webcal%3A%2F%2Fnvalekseev.github.io%2Fhpc-gpu%2Fcutoffs.ics)
- [Add to Apple Calendar or Outlook](webcal://nvalekseev.github.io/hpc-gpu/cutoffs.ics) (webcal link)
- [Calendar file](https://nvalekseev.github.io/hpc-gpu/cutoffs.ics) for any other calendar app: subscribe by URL
<!-- calendar:end -->

## Who got the hours

EuroHPC publishes the projects it awarded through its peer-reviewed calls. They are collected in
[`data/awards.csv`](data/awards.csv) (one row per project: organisation, country, system, resources,
access mode where known) and summarised in [`analyses/`](analyses/):

- [By country](analyses/by-country.md)
- [By system partition](analyses/by-partition.md)
- [Organisations with the most awards](analyses/top-organisations.md)
- [Italy in detail](analyses/italy.md)

Playground, Fast Lane, Development and Benchmark awards are not published, so they are not included.
How the data is collected: [`docs/awards-sources.md`](docs/awards-sources.md).

```sh
python -m eugpu awards            # fetch new awarded projects (polite: 6 s between requests)
python -m eugpu awards --analyse  # rewrite analyses/ from data/awards.csv
```

## Ask Claude which route fits your project

This repository includes a [Claude Code](https://claude.com/claude-code) skill,
[`eu-gpu-access`](.claude/skills/eu-gpu-access/SKILL.md). Describe your project and it tells you which
routes fit and why, the eligibility rules, the next cut-offs, and drafts an application outline. It reads
`data/routes.yaml`, so it is as current as the table.

- Clone this repository and run `claude` in it, then ask, for example: "We are a 6-person Italian startup
  fine-tuning a 7B model for legal documents. Where can we get GPU hours?"
- Or copy `.claude/skills/eu-gpu-access/` into `~/.claude/skills/` to use it anywhere: outside this
  repository it reads the published [`data/routes.yaml`](https://raw.githubusercontent.com/nvalekseev/hpc-gpu/main/data/routes.yaml).

## Contributing a route or a correction

1. Edit [`data/routes.yaml`](data/routes.yaml). Copy facts from the official page and set `verified` to
   today's date. Never guess a cut-off date.
2. If the route has its own page, add it to [`data/sources.yaml`](data/sources.yaml) with a narrow CSS
   selector, so the weekly check watches it.
3. Run `python -m eugpu build` to regenerate this table. Do not edit the table by hand: CI checks that it
   matches the data.

```sh
pip install -e ".[dev]"
python -m eugpu build
pytest
```

## License

Code: [MIT](LICENSE). Data: you are free to reuse it with a link back to this repository.
