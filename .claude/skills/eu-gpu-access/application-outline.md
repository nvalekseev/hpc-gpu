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

## National

Check the scheme's own page; the steps differ.

- `it-it4lia`: start with the orientation call with IT4LIA experts; bring the project summary, the
  GPU-hours estimate and the timeline from the sections above.
- `it-iscra`: choose the class (B/D in the call window, C monthly); PI must be at an Italian research
  institution; prepare the scientific case and the resource justification.
- `pt-inovia`: online form; pre-commercial, non-profit purposes; be ready to start within 3 months of
  approval; voucher size is fixed, so describe what you will do with it.
