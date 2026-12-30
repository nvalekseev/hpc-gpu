# Application outlines

Starting points only: each call page has an official template, and it takes precedence. Fill in what is
known; leave `[placeholders]` for everything else. Never invent numbers.

## Estimating GPU hours (all routes)

GPU hours = GPUs per run × wall-clock hours per run × number of runs, plus a margin for failed or debug runs.

| Item | Value |
|---|---|
| Model / workload | [e.g. fine-tune a 7B model on 20B tokens] |
| GPUs per run | [?] |
| Hours per run | [?] (from a measured test run, if possible) |
| Number of runs | [?] (including ablations and evaluation) |
| Margin | [10–20%] |
| **Total GPU hours** | [?] |
| Storage | [TB of data, checkpoints] |

Check the total against the route's limits and, for long projects, against the system's monthly maximum
shown on the call page.

## Playground

For `eurohpc-aif-playground`: entry level, first-come, first-served, 1–3 months.

1. Organisation: [name, country, startup/SME status]
2. Project in two sentences: [what you will build or test]
3. Why a supercomputer: [what you cannot do on your current hardware]
4. System requested: [one system; check which are unavailable in `status_note`]
5. Software stack: [frameworks, containers, libraries]
6. Resources: [GPU hours, storage, duration 1/2/3 months]
7. Team and experience: [who runs the jobs; HPC experience]
8. Expected outcome: [what you will know or have at the end]

## Fast Lane

For `eurohpc-aif-fast-lane`: up to 50,000 GPU hours, 1–3 months, for users familiar with HPC.

Everything in Playground, plus:

1. Technical readiness: [code already runs multi-GPU / multi-node? where?]
2. Measured performance: [throughput or time per step from a test run]
3. Resource justification: [the GPU-hours table above]
4. Work plan by month: [month 1 / 2 / 3 milestones]
5. Data: [datasets, licences, where they come from, personal data?]

## Large Scale

For `eurohpc-aif-large-scale`: over 50,000 GPU hours, 3, 6 or 12 months, peer reviewed at each cut-off.

1. Summary: [problem, approach, expected result]
2. Innovation and impact: [what is new; who benefits; business or societal impact]
3. State of the art: [what exists, why it is not enough]
4. Technical approach: [model, data, training/inference plan]
5. Scalability evidence: [scaling tests: GPUs vs throughput; earlier allocations, e.g. Fast Lane]
6. Resource justification: [GPU-hours table; per-month usage vs the system's monthly maximum]
7. Work plan: [milestones per quarter, deliverables, what you will publish or release]
8. Data management: [sources, licences, storage, retention]
9. Risks and mitigation: [technical, data, schedule]
10. Team: [roles, HPC and AI experience]

## AI for Science

For `eurohpc-ai-for-science`: 6 months, cut-offs, assessed on excellence, innovation and impact, and
quality of implementation.

1. Excellence: [scientific question, why AI, state of the art, novelty]
2. Innovation and impact: [expected advances, publications, open models or datasets]
3. Quality of implementation: [method, code readiness, scaling evidence, work plan, team]
4. Resources: [node hours per system, justified with the estimation table]
5. Eligibility: [academic/public applicant, or company within an EU-funded project: name the project]

## Development and Benchmark

For `eurohpc-development` (code, algorithm and AI-method development; 1 year) and `eurohpc-benchmark`
(scalability or AI application tests for a later Regular or Extreme Scale proposal; up to 3 months). Monthly
cut-offs, first come, first served within the monthly quota; access up to 2-3 weeks after submission.

1. Goal: [what will be ported, optimised or measured, and which later proposal it prepares]
2. Code: [name, language, parallelisation (MPI, OpenMP, CUDA, HIP), current largest run]
3. Plan: [tests to run, node counts, expected outputs such as a scaling curve]
4. Resources: [node hours per system, justified with the estimation table]
5. Team: [who does the work, HPC experience]

## Regular and Extreme Scale

For `eurohpc-regular` (large allocations, 1 year) and `eurohpc-extreme-scale` (extremely large
allocations on pre-exascale and exascale systems, 1 year). Scientific, industry and public administration
tracks; peer reviewed on excellence, innovation and impact, and quality of implementation; final report
within 3 months of the end.

1. Excellence: [question or product goal, state of the art, novelty]
2. Innovation and impact: [expected results, who uses them, why the allocation size is needed]
3. Quality of implementation: [method, work plan with milestones, risks]
4. Technical readiness: [scaling evidence on the requested system, e.g. from Benchmark access]
5. Resources: [node hours, storage and support per system, justified with the estimation table]
6. Track: [scientific, industry or public administration, with the PI's affiliation]

## National

Check the scheme's own page; the steps differ.

- `it-it4lia`: book the orientation call with IT4LIA experts first; choose a package (TRY, MEDIUM, LARGE or
  CONSULTING); apply on the Cineca user portal with the forms signed digitally by the legal representative;
  pick the State-aid scheme (GBER or De Minimis). LARGE is evaluated monthly (first Thursday, 12:00).
- `it-iscra` (Class B and D, in the call window) or `it-iscra-class-c` (monthly, the 15th except August and
  December): PI must be at an Italian research institution; prepare the scientific case and the resource
  justification.
- `pt-inovia`: online form; pre-commercial, non-profit purposes; be ready to start within 3 months of
  approval; voucher size is fixed, so describe what you will do with it.
- `fr-genci-dynamic` / `fr-genci-regular`: apply on eDARI as project lead; the request size decides the
  route (above 50,000 V100-equivalent GPU hours goes to Regular Access). Describe the team, the code (GPUs
  per run, memory, parallelism) and the scientific case; an activity report is due at the end.
- National AI Factories with a contact form (`fi-lumi-aif`, `de-jaif`, `de-hammerhai`, `es-bsc-aif`,
  `lu-laif`, `pl-piast`, `at-ai-at`, `se-sweden-aif`): there is no form to fill in advance. Prepare a
  one-page brief for the first meeting: organisation and size, country, the AI use case, data and its
  sensitivity, the run shape and a GPU-hour estimate (see above), when you need to start, and whether you
  will use the results commercially. Ask about costs and State-aid rules before you rely on free access.
- Any other national scheme: there is no ready outline here. For a peer-reviewed call use the Regular and
  Extreme Scale headings above, for a small or test project the Development and Benchmark ones, and take the
  form, page limits and language from the scheme's page (`url`).
