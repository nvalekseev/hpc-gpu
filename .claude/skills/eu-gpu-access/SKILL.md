---
name: eu-gpu-access
description: Find which public GPU compute routes in Europe fit a project (EuroHPC AI Factories Playground, Fast Lane, Large Scale, AI for Science, Development, Benchmark, Regular, Extreme Scale, the national AI Factories such as LUMI, JAIF, HammerHAI, AI:AT, BSC and PIAST, and national schemes across Europe such as GENCI, IT4LIA, ISCRA, InovIA, NHR, CSCS, NAISS and the UK AIRR), explain their eligibility rules and next cut-offs, and draft an application outline. Use when someone asks how to get free or public GPU hours, supercomputer time or AI Factory access in Europe, or wants help preparing an application.
---

# EU GPU access

Help a founder, researcher or public body find the public GPU compute they can apply for, and get an
application started. Everything factual comes from this repository's data, which is checked against the
official pages; never answer from memory about statuses, hours or dates.

## 1. Learn about the project

Ask only what you need, at most five questions in one message, and skip anything already said:

1. **Who is applying?** Startup, SME, larger company, university or research institute, public body.
   Which country is the organisation (and, for researchers, the PI's institution) in?
2. **What is the work?** Training or fine-tuning a model, inference, an AI method for science,
   simulation, porting or scaling code. Commercial product, pre-commercial innovation, or open research?
   Is it part of an EU-funded project (Horizon Europe, Digital Europe)?
3. **How much compute?** Rough GPU hours, or the run shape: GPUs per run × hours per run × number of runs.
4. **When?** When must the work start, and for how long?
5. **Experience?** Have they run on a supercomputer (Slurm, multi-node) before?

## 2. Read the data

Read `data/routes.yaml`. If it is not in the current directory (the skill was copied elsewhere), read the
published copy at https://raw.githubusercontent.com/nvalekseev/hpc-gpu/main/data/routes.yaml instead.

The file is long, often more than one read returns, and a partial read silently drops whole countries. Every
id starts with its scope: `eurohpc-` for EU-wide routes, otherwise the country code (`de-`, `gb-`). So list
the ids first (search for `- id:`), then read in full the `eurohpc-` rows, the rows of the user's country and
the rows named under "Open beyond their own country" below.

For each route use `name`, `scope`, `audience`, `eligibility`, `gpu_hours`, `duration`, `time_to_access`,
`cost`, `status`, `status_note`, `cutoffs`, `cutoff_time`, `call_closes`, `machines`, `url` and `verified`.

- `status`: `open` takes applications now or in dated rounds, `continuous` takes them at any time, `upcoming`
  is not open yet, `closed` takes none. A round can still be ahead: `status_note` says when it opens.
- `cost`: `free`, `free-for-open-research` (free only if results are published; companies may pay), `paid`, or
  `not-stated` (the page gives no price: tell them to ask before relying on free access).
- Work out the next cut-off from today's date: the first date in `cutoffs` on or after today, else
  `call_closes` if still ahead. If `call_closes` has passed, the route is closed whatever `status` says.
- If an `open` route has `cutoffs` but all are past and there is no `call_closes`, say "next date not
  published yet", give the last one and link the page. Never work out the next date from the pattern.
- `cutoffs` may cover only part of a route: read `status_note` too. For `it-it4lia` they are for LARGE only.
- Give a cut-off time only if `cutoff_time` or `status_note` states one.
- If `audience` is missing, the page does not say who can apply: keep the route and say so.
- If a route's `verified` date is more than 30 days old, say so and tell them to check the page first.
- `status_note` often lists GPU systems that are unavailable because of demand: pass that on, because it
  changes which system to request.

## 3. Match

Sort the routes you read into **Fits**, **Might fit** (something to check: name each open point) or **Does not fit**. Give a
one-line reason for the ones worth naming and group the rest (e.g. "other countries' national schemes: need a
local institution"). If nothing lands in **Fits**, say so first, then rank the **Might fit** routes. General rules, always confirmed against the route's `eligibility` text:

- **Companies with an AI project** look at the AI Factories industrial modes:
  `eurohpc-aif-playground` (entry level, small, fast), `eurohpc-aif-fast-lane` (up to 50,000 GPU hours,
  short projects, HPC experience expected), `eurohpc-aif-large-scale` (over 50,000 GPU hours, peer reviewed,
  cut-offs). Under the AI Factories Terms of Reference access is free for eligible companies established in
  the EU or an associated country, but only SMEs and startups may use the results commercially; results
  must be published (confidential parts excepted) and a final report is due 3 months after the allocation.
  The hosting AI Factory's own terms prevail where they differ, so tell larger companies to check them.
- **SME** means under 250 staff, and turnover up to EUR 50 million or a balance sheet up to EUR 43 million (EU
  definition). For a larger company that must sell the results, the AI Factory modes do not fit unless the
  hosting AI Factory's own terms allow it. Look instead at the `paid` rows and the rows with `industry` in
  `audience`, in its own country and in the list below, and tell it to ask about commercial use and price.
  `eurohpc-regular` also takes industry, AI included: tell it to check the terms on commercial use there.
- **No supercomputer experience**: prefer `eurohpc-aif-playground` or a national AI Factory, which guide new
  users. Fast Lane expects experience.
- **Outside the EU** (e.g. the UK, Switzerland, Türkiye, Norway): the data does not list which countries are
  associated, so do not decide it from memory. Put the EU-wide routes under **Might fit** and tell them to
  check their country on the call page.
- **Researchers and public bodies** look at `eurohpc-ai-for-science` for AI work, and at
  `eurohpc-regular` / `eurohpc-extreme-scale` for very large allocations. `eurohpc-development` and
  `eurohpc-benchmark` are for porting, optimising and scaling tests before a big proposal.
- **A company inside an EU-funded R&I project** may use `eurohpc-ai-for-science`.
- **A company with non-AI work** (simulation, CFD, materials, engineering) is not served by the AI Factory
  modes: point it to the industry track of `eurohpc-regular` or `eurohpc-extreme-scale`, with
  `eurohpc-development` or `eurohpc-benchmark` first to port and scale the code.
- **National schemes** normally only apply to organisations in that country: in Italy `it-it4lia` (startups and
  MSMEs with an operational unit in Italy; free as State aid), `it-iscra` (Class B and D calls) and
  `it-iscra-class-c` (monthly, small projects), both for a PI at an Italian research institution; in
  Portugal `pt-inovia` (pre-commercial, non-profit purposes only); in France `fr-genci-dynamic` (up to
  50,000 V100-equivalent GPU hours, any time) and `fr-genci-regular` (larger, twice-yearly cut-offs), both
  for open research by teams in or associated with a French research organisation.
- **More national schemes**, by country. Read the row for conditions; most need an institution in the country:
  - Researchers: `de-nhr-normal`, `de-nhr-large`, `de-gcs-regular`, `de-gcs-large-scale`, `de-kisski`,
    `ch-cscs-small`, `ch-cscs-production`, `ch-cscs-chronos`, `ch-swiss-ai-small`, `ch-swiss-ai-flagship`,
    `at-asc-projects`, `at-aureleo-booster`, `be-vsc-tier1-starting`, `be-vsc-tier1`, `be-lumi-share`,
    `nl-surf-small`, `nl-nwo-large`, `ie-ichec-class-c`, `ie-ichec-class-ab`, `fr-genci-strategic`,
    `es-res-hpc-ai`, `es-res-fast-track`, `pt-fct-a0-a1`, `pt-fct-a2-a3`, `gr-aris-production`,
    `gr-aris-preparatory`, `cy-cyi-hpcf`, `tr-truba-mn5`, `hr-srce-supek`, `gb-airr-gateway`,
    `gb-dirac-seedcorn`, `se-naiss-small`, `se-naiss-medium`, `se-naiss-large`, `se-berzelius`,
    `no-sigma2-national`, `no-sigma2-ssew`, `dk-deic-national`, `dk-deic-sandbox`, `fi-csc-lumi`,
    `fi-csc-roihu`, `fi-lumi-extreme-scale`, `is-irei`, `ee-etais`, `lv-rtu-hpc`, `pl-plgrid-grant`,
    `pl-lumi-test`, `pl-lumi-regular`, `cz-it4i-fast-track`, `cz-it4i-open-access`, `cz-metacentrum`,
    `sk-hpc-testing`, `sk-hpc-standard`, `hu-komondor-preparatory`, `hu-komondor-research`,
    `hu-hun-ren-cloud`, `si-sling-test-development`, `si-sling-research`.
  - Companies: `fi-lumi-accelerator` (young AI startups and SMEs in ten countries), `gb-airr-rapid`,
    `gb-sovereign-ai-airr`, `lu-luxprovide-initiate`, `lu-luxprovide-cashback`, `at-asc-pay-per-use`,
    `hu-komondor-test-before-invest`, `si-sling-pilot-business`. Some researcher routes also list
    companies in `audience`, so filter on that field too.
- **Open beyond their own country**, so check these for everyone:
  - The row says so: `fi-lumi-accelerator`, `fi-lumi-aif`, `es-bsc-aif`, `lu-luxprovide-initiate`,
    `es-res-hpc-ai`, `es-res-fast-track`, `ch-cscs-production`, `ch-cscs-chronos`.
  - The row names no country, so tell them to ask first: `de-jaif`, `de-kisski`, `lu-laif`, `pl-piast`,
    `gr-pharos`, `at-asc-pay-per-use`, `hu-komondor-test-before-invest`, `si-sling-pilot-business`,
    `lv-rtu-hpc`.
- **National AI Factories** are a way in run by the host country's factory. Most work through a contact
  form and a first meeting rather than a dated call, and several publish no hours or prices, so say so
  rather than guess:
  - Own access, usually free for startups and SMEs: `fi-lumi-aif` (mainly Czechia, Denmark, Estonia,
    Finland, Norway and Poland; others are sent to the EuroHPC calls), `de-jaif`, `de-hammerhai`
    (organisations based in Germany), `es-bsc-aif` (focus on Spain, Portugal, Türkiye and Romania),
    `lu-laif`, `pl-piast` and `gr-pharos` (online form; EuroHPC still lists its service start as 'NA').
  - Help with the EuroHPC calls rather than an own allocation: `at-ai-at` (companies need a VAT number;
    no production hosting) and `se-sweden-aif`.
  - Not open yet (`status: upcoming`, nothing to apply to): `bg-brain`, `cz-czai`, `es-1healthai`,
    `lt-litai`, `nl-nlaif`, `pl-gaia`, `ro-roaif`, `si-slaif`. Mention them only to say the
    country's factory is coming, and point to the EU-wide AI Factories calls meanwhile.
- Size: compare their GPU hours with `gpu_hours`. Mind the unit: node hours are not GPU hours (multiply by
  the GPUs per node of that machine), and core hours or billing units do not convert. If the row does not let
  you convert, say the size needs checking. Over 50,000 GPU hours rules out Fast Lane; a first test
  of a few thousand hours points to Playground or a national scheme.
- Timing: if they need to start within days, prefer routes with fast `time_to_access` or "Any time"; for
  cut-off routes, give the next cut-off and how long after it access starts.

## 4. Answer

Reply with:

1. **Best options**, ranked, each with: why it fits, GPU hours and duration, next cut-off (date and time)
   or "apply any time", how fast access starts, system notes, and the link (`url`).
2. **Also possible / not a fit**, one line each.
3. **What to do this week**: the first concrete step (e.g. "read the Fast Lane template, then estimate
   GPU hours per run").
4. Always end with: "Data last checked on <verified date>. Confirm on the official page before applying."

## 5. Draft an application outline (when asked)

Use `.claude/skills/eu-gpu-access/application-outline.md` for the route type. Fill in what the user told
you; leave everything else as a clearly marked placeholder such as `[GPU hours per run: ?]`. Never invent
numbers, results, team members, partners or benchmarks. Remind them that the official template on the call
page takes precedence over this outline.

## Background

- Data and statuses: `data/routes.yaml` (the README table is generated from it).
- Who got hours before (useful for "is my project the kind they fund?"): `data/awards.csv` and the
  summaries in `analyses/` when present; these cover peer-reviewed modes only.
