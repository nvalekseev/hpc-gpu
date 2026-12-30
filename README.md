# EU GPU access

How to get public GPU compute in Europe, in one table: who can apply, how many GPU hours, how fast,
whether it is open today, and the next cut-off. Many routes are free for startups, SMEs and researchers.
The table is rebuilt every day from [`data/routes.yaml`](data/routes.yaml), and a weekly job checks
official pages for changes.

**What is covered:** the EuroHPC calls, national AI Factories, and national schemes in 28 countries, from
the UK and Switzerland to Türkiye. A scheme is listed only if an official page confirms GPUs and a way to
apply. **Not covered yet:** countries where no such page was found (for example Malta, Serbia, Ukraine and
Moldova), schemes run by one university for its own staff, and commercial clouds.
[Additions are welcome](#contributing-a-route-or-a-correction).

## Routes

EU-wide calls come first, then one section per country with its national AI Factory and national
schemes. Many AI Factories take requests through a contact form rather than a dated call, and some
publish no hours or prices. "Upcoming" rows are AI Factories or calls you cannot apply to yet; until an AI
Factory opens, use the EU-wide AI Factories calls. National schemes mostly serve researchers in that
country.

<!-- routes:start -->
<!-- built: 2026-12-30 -->

### EU-wide

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [AI Factories Playground](https://eurohpc-ju.europa.eu/playground-access-ai-factories_en) | Industry users, new or entry level; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | small allocations (per-system limits on the call page) | 1, 2 or 3 months | within 2 working days | Open (MeluXina GPU, Discoverer GPU, JUPITER Booster, Leonardo Booster and Arrhenius GPU unavailable due to demand; MareNostrum 5 ACC and Vega GPU limited) | Any time |
| [AI Factories Fast Lane](https://eurohpc-ju.europa.eu/fast-lane-access-ai-factories_en) | Industry users familiar with HPC; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | up to 50,000 | 1, 2 or 3 months | within 4 working days | Open (JUPITER Booster, Arrhenius GPU, MeluXina GPU, Discoverer GPU and Leonardo Booster unavailable due to demand; MareNostrum 5 ACC limited) | Any time |
| [AI Factories Large Scale](https://eurohpc-ju.europa.eu/large-scale-access-ai-factories_en) | Industry users with high-impact AI work; peer reviewed; free for companies in the EU or associated countries; only SMEs and startups may use the results commercially | over 50,000 | 3, 6 or 12 months | within 10 working days of the cut-off | Closed (all systems unavailable for new allocations due to demand) | Not yet published |
| [AI for Science and Collaborative EU Projects](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-ai-science-and-collaborative-eu-projects_en) | Scientific and public-sector users; industry only within EU-funded R&I projects (e.g. Horizon Europe, Digital Europe) | node hours, per-system limits on the call page | 6 months | within 1 month of the cut-off | Open | Not yet published |
| [EuroHPC Development Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-development-access_en) | Code, algorithm and AI-method development before applying for Regular or Extreme Scale | small number of node hours | 1 year | up to 2-3 weeks after submission | Open (monthly cut-offs; first come, first served within the monthly quota) | Not yet published |
| [EuroHPC Benchmark Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-benchmark-access_en) | Scalability tests and AI application tests ahead of a Regular or Extreme Scale proposal | limited number of node hours | up to 3 months | up to 2-3 weeks after submission | Open (monthly cut-offs; first come, first served within the monthly quota) | Not yet published |
| [EuroHPC Regular Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-regular-access-mode_en) | All fields of science, industry and public sector; separate scientific, industry and public administration tracks | large allocations in node hours | 1 year | about 4 months after the cut-off | Open (continuously open; cut-offs announced on the call page) | Not yet published |
| [EuroHPC Extreme Scale Access](https://eurohpc-ju.europa.eu/eurohpc-ju-call-proposals-extreme-scale-access-mode_en) | High-impact research needing extremely large allocations; scientific, industry and public administration tracks | extremely large allocations in node hours | 1 year | up to 6 months after the cut-off | Open (continuously open; cut-offs announced on the call page) | Not yet published |

### Austria

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [AI:AT access to EuroHPC](https://ai-at.eu/en/services/exclusive-access-to-the-european-hpc-infrastructure/) | Companies (startup to corporate), public administration, academia and research institutions; companies need a valid VAT number; inference for tests only, no production hosting | per EuroHPC track: Playground 5,000; Fast Lane 10,000-50,000; AI for Science 20,000-90,000; Large Scale case by case | 3 to 12 months by track | from days (Playground) to about 4 weeks (AI for Science) | Open (online form, then onboarding; AI:AT follows up after two weeks; EuroHPC has closed Large Scale to new applications) | Any time |
| [ASC projects for partner institutions](https://asc.ac.at/access/) | Scientific staff of ASC partner universities; staff of some other Austrian institutions apply through their institution's collective project | not stated | up to 1 year | — | Open (peer-reviewed project application; no deadlines on the page) | Any time |
| [ASC pay-per-use access](https://asc.ac.at/access/) | Companies, and academic, research and public institutions that are not ASC partners | not stated | not stated | — | Open (ask support@asc.ac.at; startups, SMEs and public administration can ask info@advanced-computing.at for a free proof-of-concept test) | Any time |
| [AURELEO Booster (Austrian share of LEONARDO)](https://asc.ac.at/access/aureleo-austrian-users-at-leonardo-supercomputer) | Researchers at Austrian academic or research institutions who hold a funded, peer-reviewed project | not stated | 1 year (29 June 2027 - 29 June 2028) | projects start 29 June 2027 | Upcoming (call opens at the beginning of May 2027) | 2027-05-23 |

### Belgium

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [VSC Tier-1 Compute projects](https://www.vscentrum.be/tier-1) | Researchers at universities, Flemish strategic research centres (SOCs) and Flemish public knowledge institutions | 1,000 to 40,000 GPU hours | 8 months | — | Open (submit any time through EasyChair; reviewed after each cut-off; Hortense is being phased out) | 2027-02-08 |
| [VSC Tier-1 Starting Grant](https://www.vscentrum.be/tier-1) | Researchers at universities, Flemish strategic research centres (SOCs) and Flemish public knowledge institutions | up to 1,000 GPU hours | 8 months | — | Continuous (short application form by email; meant to prepare a regular project) | Any time |
| [LUMI Belgian share](https://www.enccb.be/GettingAccess) | Academic users at Belgian institutions and industry users from organisations located in Belgium | not stated | not stated | — | Open (last rounds: 15 February 2027 for the Belgian track, 5 April 2027 for development projects (reviewed monthly); free for companies only if results are open and published) | 2027-02-15 23:59 CET (15 February) |

### Bulgaria

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [BRAIN++ AI Factory](https://eurohpc-ju.europa.eu/ai-factories/bulgaria_en) | Not stated yet | not published yet | not published yet | — | Upcoming (EuroHPC lists the service start as 'NA'; access to Discoverer++ once fully operational) | — |

### Croatia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [SRCE Advanced Computing (Supek and Vrančić)](https://www.srce.unizg.hr/en/advanced-computing) | Competitively funded public research projects registered in CroRIS with a Croatian public university or institute as partner; also theses and teaching at those institutions | not stated | length of the research project, thesis or course | decision within 5 working days | Open (web application at computing.srce.hr, Croatian AAI login needed) | Any time |

### Cyprus

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Aphroditi national HPC-AI facility access](https://hpcf.cyi.ac.cy/access_policy.html) | R&D and innovation projects from academia, research organisations, public bodies and SMEs in the national research and innovation community; large companies and commercial use pay | fast track up to 3,000 B200 or 11,000 RTX GPU hours; medium up to 10,000 or 25,000; larger case by case | 3 months, renewable | fast track 2 to 3 working days, medium 1 week | Continuous (rolling; request an account in the HPC ticketing system, then apply in ColdFront; free for R&D, paid for commercial use) | Any time |

### Czechia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Czech AI Factory (CZAI)](https://eurohpc-ju.europa.eu/czechia_en) | 'designed to serve all Czech and European AI industrial, academic, and public institutions' | not published yet | not published yet | — | Upcoming (no way to apply yet; will be linked to the new KarolAIna supercomputer) | — |
| [IT4Innovations Open Access Grant Competition](https://www.it4i.cz/en/for-users/open-access-competition) | Employees of a Czech research organisation; new applicants need one completed Fast Track project first | up to 10 300 Karolina GPU node-hours and 15 500 LUMI-G node-hours per request | 12 months (24 or 36 for multi-year projects) | decision within 55 days of the cut-off | Upcoming (three rounds a year (February, June, October); the last closed on 24 November 2026, the next is announced in February 2027; hour limits are those of the last round) | — |
| [IT4Innovations Fast Track Access](https://www.it4i.cz/en/for-users) | Employees of a Czech research organisation | not stated | max. 4 months | decision within 7 working days | Continuous (submit the form via the web portal at any time; meant for tests and as preparation for the Open Access competition) | Any time |
| [MetaCentrum (e-INFRA CZ)](https://metavo.metacentrum.cz/en/application/index.html) | Employees and students of Czech academic and research institutions; others through a sponsored account in a joint non-commercial project with a Czech group | not stated | not stated | — | Open (register online for an account; no call and no GPU quota given; yearly report asked) | Any time |

### Denmark

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [DeiC national HPC call](https://www.deic.dk/en/supercomputing/Apply-for-HPC-resources) | Scientific staff and students at the eight Danish universities; companies only as co-applicants in a university project. | at least 5,000 GPU hours (or 100,000 CPU core hours) | 1 year | — | Closed (Two calls a year. The H1-2027 call closed on 1 September 2026; no H2-2027 dates published yet.) | — |
| [DeiC HPC Sandbox](https://www.deic.dk/en/supercomputing-hpc/computing-power-through-deic/hpc-sandbox) | Everyone affiliated with a Danish university, for tests, student projects and short projects. | not stated | not stated | often processed week to week | Continuous (Apply any time with the form in the DeiC Helpdesk (up to 750 characters). 5% of every national facility is set aside for it.) | Any time |

### Estonia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [ETAIS (Estonian Scientific Computing Infrastructure)](https://etais.ee/en/) | Research groups and companies in Estonia, from the public and private sector. | not stated | not stated | — | Open (Order through the self-service portal minu.etais.ee or ask etais@etais.ee for a quote; no deadlines given. University of Tartu GPUs from €0.5 per GPU hour; B200 only for the public sector and universities.) | Any time |

### Finland

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [LUMI AI Factory national access](https://lumi-ai-factory.eu/pricing-and-eligibility/) | Startups, SMEs, large companies, public bodies and research organisations, mainly from Czechia, Denmark, Estonia, Finland, Norway and Poland; free for startups and SMEs for R&D, large companies pay | not stated; usually starts with a small pilot, then sized with the team | not stated | — | Open (contact form; customers from other countries are sent to the EuroHPC calls) | Any time |
| [Finnish LUMI Extreme Scale Access 2027](https://lumi-supercomputer.eu/finnish-lumi-extreme-scale-access-call-2027/) | Researchers in Finnish higher education, research institutions and private companies; results should be open. | up to 2 million GPU-hours | 12 months | — | Open (Apply with the online form by 17 January 2027; projects should start in April 2027. A final call is planned for autumn 2027. Finnish LUMI services are free for academic research; the call page gives no price for companies.) | 2027-01-17 23:59 EET |
| [Finnish LUMI share: Development, Benchmark and Regular Access](https://research.csc.fi/lumi-access) | Members of Finnish universities and state research institutes; companies buy access through LUMI Commercial Access. | Development and Benchmark 5,000; Regular 100,000 GPU-h | 12 months (Benchmark 3 months) | 1-4 weekdays (Development, Benchmark); 1-2 weeks (Regular) | Continuous (Apply in MyCSC; new LUMI users start with Development Access. Free for academic research; commercial users pay and contact the CSC Service Desk.) | Any time |
| [CSC Roihu (national supercomputer)](https://research.csc.fi/service/roihu/) | Users with a CSC project for research or education; companies contact the CSC Service Desk. | GPU billing units; size not stated | up to 1 year of usage per application | small requests immediately; others from 1-4 weekdays | Open (Create a CSC project in MyCSC and apply for GPU billing units. Free use requires published results; commercial users pay.) | Any time |
| [LUMI Accelerator Programme](https://lumi-ai-factory.eu/accelerator-program/) | AI startups and SMEs registered no more than 3 years before the deadline in Belgium, Czechia, Denmark, Estonia, Finland, Iceland, Latvia, Norway, Poland or Switzerland | up to 5,000 GPU-hours | 12 weeks from 15 February 2027 | decision on 1 February 2027 | Open (10 companies selected; no equity taken; online, with an in-person Demo Day in Espoo; apply via F6S) | 2027-01-11 17:00 CET |

### France

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [GENCI Dynamic Access (eDARI)](https://www.edari.fr/) | Academic or industrial research by teams in or associated with a French research organisation; results must be published | up to 50,000 V100-equivalent GPU hours (1 H100 = 4 V100) | 1 year | a few days to a few weeks | Open (open all year) | Any time |
| [GENCI Regular Access (eDARI)](https://www.edari.fr/) | Academic or industrial research by teams in or associated with a French research organisation; results must be published | above 50,000 V100-equivalent GPU hours; projects average 250,000 normalised GPU hours | 1 year | even-numbered allocations start in May, odd-numbered in November | Open (applications all year, evaluated twice a year; this round is allocation A22) | 2027-02-08 09:00 (time zone not stated) |
| [GENCI Strategic Access (Allocations Stratégiques)](https://www.edari.fr/documentation/index.php/Documentation_compl%C3%A8te) | French companies and academic labs with a project of strategic interest; academic cooperation or open-sourcing weighs strongly | 128 to 1,024 H100 GPUs (not stated in hours) | up to 6 months (1,024 GPUs: 1-2 months) | 5 weeks | Continuous (apply on eDARI all year; needs an earlier Dynamic or Regular Access project and an interministerial decision; only a few projects a year) | Any time |

### Germany

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [JUPITER AI Factory (JAIF) one-stop shop](https://jaif.ai/) | Startups, SMEs, industrial partners, researchers and public institutions; JAIF assesses the needs and finds the right infrastructure | not stated | not stated | — | Open (request through the contact form; no call dates) | Any time |
| [HammerHAI access](https://www.hammerhai.eu/get-started/) | Companies, startups and researchers based in Germany; access after a concierge meeting and written agreement to the terms | agreed case by case (the request states the GPU or TPU hours needed) | not stated | requests 'can generally be facilitated quickly' | Open (request by email; the site says the process may change) | Any time |
| [NHR Normal Project](https://www.nhr-verein.de/access-support/hpc-access) | Principal investigator with a doctorate at a German university (including FH/HAW) | about 100,000 GPU hours (guideline, varies by centre) | 1 year by default | 3-5 days for a first contingent, 2-6 weeks for full approval | Continuous (apply any time through NHR JARDS (NHR@Göttingen and NHR@ZIB use the quarterly dates); smaller Starter and Test projects also any time) | Any time |
| [NHR Large Project](https://www.nhr-verein.de/access-support/hpc-access) | Principal investigator with a doctorate at a German university (including FH/HAW) | about 500,000 GPU hours (guideline, varies by centre) | 1 year by default | 3-5 days for a first contingent; full award at the quarterly meeting | Open (quarterly deadlines; a project starts one quarter after its deadline (apply by 1 Jan 2027 to start on 1 Apr 2027)) | 2027-01-01 |
| [GCS Large-Scale Projects](https://www.gauss-centre.eu/for-users/hpc-access) | Researchers at German universities and publicly funded research institutions | at least 140,000 GPU hours (SuperMUC-NG Phase 2) or 25,000 node-hours (Hunter, 4 APUs per node); JUPITER minimum is set in FLOP | 1 year (1 May 2027 - 30 April 2028) | allocation starts 1 May 2027 | Upcoming (call opens 11 January 2027, for the period 1 May 2027 to 30 April 2028; usually two calls a year) | 2027-02-15 17:00 CET |
| [GCS Regular Projects](https://www.gauss-centre.eu/for-users/hpc-access) | Researchers at German universities and publicly funded research institutions | below the large-scale minimum (140,000 GPU hours on SuperMUC-NG Phase 2; 25,000 node-hours on Hunter) | not stated | — | Continuous (any time for Hunter and SuperMUC-NG Phase 2; JUPITER only with the large-scale call (next 11 January - 15 February 2027)) | Any time |
| [KISSKI compute access](https://docs.hpc.gwdg.de/start_here/kisski_application_process/index.html) | Companies and researchers, mainly from sensitive and critical infrastructure such as health and energy | up to 50,000 GPU hours per project | up to 1 year, one extension possible | almost immediately below 25,000 GPU hours; longer above | Continuous (form behind the 'book' button on the KISSKI service page, needs an Academic Cloud account; free use is limited to non-commercial research in pilot projects) | Any time |

### Greece

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Pharos AI Factory](https://pharosfactory.ai/) | Startups, corporates and SMEs, research and academia, public sector; Pharos assesses each request | not stated | not stated | — | Open (request through the online form; no call dates; EuroHPC still lists the service start as 'NA') | Any time |
| [ARIS production projects (21st call)](https://www.hpc.grnet.gr/en/21st-call-for-proposals-for-production-projects/) | Principal investigator at a Greek academic or research institute; open research in any field | up to 2.5 million core hours per project; the call has 1.5 million core hours on the GPU island in total | 12 months | access starts February 2027 | Open (21st call; proposals are peer reviewed) | 2027-01-04 18:00 (time zone not stated) |
| [ARIS preparatory access](https://www.hpc.grnet.gr/en/preparatory-access/) | Scientists and researchers at academic or research institutions in Greece | up to 25,000 core hours on the GPU island | Type A up to 2 months, Type B up to 4 months | result within 10 working days; start up to one month after evaluation | Continuous (online form, no deadline) | Any time |

### Hungary

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Komondor academic research projects](https://docs.hpc.dkf.hu/calls/index.html) | Universities and research institutes in Hungary | as specified in the proposal | not stated | project starts about a month after the deadline | Open (quarterly deadlines; apply on the HPC Portal with an eduID login) | 2027-02-28 |
| [Komondor preparatory and educational projects](https://docs.hpc.dkf.hu/calls/index.html) | Universities and research institutes in Hungary | 62.5, 156.25 or 312.5 GPU-hours | not stated | within 1 week | Continuous (three fixed packages; apply on the HPC Portal with an eduID login) | Any time |
| [Komondor Test Before Invest (pilot access)](https://docs.hpc.dkf.hu/calls/index.html) | Industry, companies, SMEs and the public sector | 218.75 GPU-hours | 60 days | by agreement | Continuous (on demand through the HPC Portal; described as a free trial, but listed at EUR 3600 for users without enough de minimis aid; larger production projects by agreement at EUR 1.115 per GPU-hour) | Any time |
| [HUN-REN Cloud GPU projects](https://science-cloud.hu/en/gpu-eroforras-gazdalkodasi-szabalyzat) | Hungarian research institutes and higher education, with an eduID login | not stated | 3 months, or 1 year for service and umbrella projects | — | Open (send the request form with the GPU form; when GPUs run short, requests wait for a quarterly review (March, June, September, December)) | Any time |

### Iceland

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [IREI HPC (Icelandic e-Research Infrastructure)](https://irhpcwiki.hi.is/docs/intro) | Researchers at Icelandic universities and public research institutes, and independent researchers funded by public grants. | not stated | not stated | — | Open (Direct application through the service portal, with a project description, expected completion time and resources needed; no deadlines given.) | Any time |

### Ireland

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [ICHEC National Service: Class C](https://www.ichec.ie/node/171) | Group leaders, professors, lecturers and postdocs | up to 2,500 normalised node-hours (1 GPU node-hour counts as 3.37) | 3-6 months | review target 1 week | Continuous (rolling call, meant for first access, porting and benchmarking) | Any time |
| [ICHEC National Service: Class A and B](https://www.ichec.ie/node/171) | Group leaders, professors and lecturers; postdocs for Class B only | Class B up to 25,000, Class A up to 250,000 normalised node-hours (1 GPU node-hour counts as 3.37) | Class B 12-18 months, Class A 18-24 months | April round: decision 14 May, start 21 May 2027 | Open (submit any time, decided per call; the 1 April 2027 round is for Class B only) | 2027-04-01 |

### Italy

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [IT4LIA AI Factory call (startups and MSMEs)](https://it4lia-aifactory.eu/call-for-access-to-it4lia-ai-factory-services/) | Startups and MSMEs; a company based outside Italy needs an operational unit in Italy; free, granted as State aid (GBER or De Minimis) | TRY 1,500; MEDIUM 10,000; LARGE 30,000 to 155,000 GPU hours | TRY 3, MEDIUM 6, LARGE 12 months | TRY and MEDIUM first come, first served | Open (applications since 16 Nov 2026, no closing date; the monthly dates are for LARGE only, TRY and MEDIUM are processed as they arrive) | 2027-01-07 12:00 (time zone not stated) |
| [ISCRA Class B and D calls](https://www.hpc.cineca.it/hpc-access/access-cineca-resources/iscra-projects/iscra-call-calendar/) | Researchers affiliated to an Italian research organisation; PI at an Italian institution | depends on project class (sizes on the Cineca ISCRA pages) | depends on project class | accounts six months after the call deadline | Open (call open 7 Dec 2026 to 21 Jan 2027; next call 24 May to 18 Jun 2027) | 2027-01-21 23:59 (time zone not stated) |
| [ISCRA Class C (monthly)](https://www.hpc.cineca.it/hpc-access/access-cineca-resources/iscra-projects/iscra-call-calendar/) | Researchers affiliated to an Italian research organisation; PI at an Italian institution | Class C size (on the Cineca ISCRA pages) | depends on project class | within 45 days of the cut-off | Open (continuous submission; cut-off on the 15th of each month except August and December) | 2027-01-15 |

### Latvia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [RTU HPC Center / National Open HPC platform](https://hpc.rtu.lv/hpc/hpc-services/using-hpc/?lang=en) | Students, academic staff, researchers and SMEs, including users outside RTU; commercial use needs an agreement with the centre. | free trial for companies: 200 GPU hours; otherwise not stated | not stated | usually 1 to 2 weeks for new users | Open (Fill in the application form; no deadlines given. The national platform (RTU and University of Latvia services) is by invitation, requested from the RTU HPC Center.) | Any time |

### Lithuania

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [LitAI Factory](https://eurohpc-ju.europa.eu/lithuania_en) | Not stated yet | not published yet | not published yet | — | Upcoming (no way to apply yet; to be hosted at the LRTC VDC3 data centre in Vilnius) | — |

### Luxembourg

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Luxembourg AI Factory](https://aifactory.lu/about/meluxina-ai) | Businesses of all sizes, with dedicated pathways for SMEs and startups | not stated | not stated | — | Open (contact form; businesses can use the existing MeluXina now, MeluXina-AI is 'scheduled to go live in 2026') | Any time |
| [LuxProvide INITIATE](https://www.luxprovide.lu/programs/) | Startups founded within the last 5 years, also outside Luxembourg, with no earlier LuxProvide contract or credits | not stated | up to 6 months | — | Open (apply on the LuxProvide website; subject to hardware availability) | Any time |
| [LuxProvide Cashback 80%](https://www.luxprovide.lu/programs/) | Startups and SMEs that first request innovation aid from the Luxembourg Ministry of the Economy | not stated | not stated | — | Open (paid use with up to 80% back; a state aid request to the Ministry of the Economy must come first) | Any time |

### Netherlands

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Dutch AI Factory (NLAIF)](https://eurohpc-ju.europa.eu/netherlands_en) | Not stated yet | not published yet | not published yet | — | Upcoming (no way to apply yet; the consortium 'would host' a new AI-optimised supercomputer) | — |
| [NWO Computing Time: large requests](https://www.nwo.nl/en/calls/computing-time-on-national-computing-facilities) | Researchers with a tenured or tenure-track position at a Dutch research organisation listed by NWO | more than 1,000,000 SBU on Snellius, or more than 14,000 GPU hours on LUMI | up to 2 years (LUMI: up to 1 year) | — | Continuous (submit any time until the 2027 call ends; the committee meets five times a year) | 2027-12-30 (call closes) |
| [Small Compute Applications (NWO)](https://www.surf.nl/en/small-compute-applications-nwo) | Researchers at listed Dutch research organisations; a temporary contract is enough if it covers the project | up to 1,000,000 SBU on Snellius, or up to 14,000 GPU hours on LUMI | up to 1 year | 1-2 weeks | Continuous (apply directly to SURF; one application per service per year) | Any time |

### Norway

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Sigma2 national e-infrastructure call](https://www.sigma2.no/apply-e-infrastructure-resources) | Researchers in Norway from academia, industry and public administration. | not stated | 6-month periods (1 April to 30 September, 1 October to 31 March) | — | Open (Two calls a year; the last closed on 26 August 2026, the next is due in January 2027 for a 1 April start (deadline usually in February). Late applications are accepted at lower priority. Non-commercial projects pay from 5.6 NOK per GPU hour.) | Any time |
| [Sigma2 Small Scale Exploratory Work (SSEW)](https://www.sigma2.no/node/27) | Students and researchers at Norwegian universities and research institutions, for testing only. | up to 150 GPU-hours on LUMI | 3 months | — | Continuous (Apply any time with the online form. Companies and public bodies are sent to the National Competence Centre for HPC.) | Any time |

### Poland

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [PIAST-AI Factory](https://www.psnc.pl/piast-ai/business/) | SMEs and startups (business offer) and researchers (science offer); 'free or low-cost access' | not stated | not stated | — | Open (contact PCSS; starts with a workshop and a proof of concept) | Any time |
| [Gaia AI Factory](https://gaia.plgrid.pl/en) | aims to give 'startups, researchers, and institutions' access to computing | not published yet | not published yet | — | Upcoming (EuroHPC lists the service start as 'To be confirmed soon') | — |
| [PLGrid computing grants](https://guide.plgrid.pl/en/portal-for-science/grants/plgrid) | Employees of Polish academic or scientific units and PhD students can create a grant; other uses are on commercial terms | not stated | not stated | no longer than 7 working days | Open (apply in the PLGrid Portal; no call dates given; a small pilot grant (1000 computing hours) is available within an hour; companies pay by price list) | Any time |
| [LUMI grants for Polish scientists (regular)](https://guide.plgrid.pl/en/portal-for-science/grants/lumi/computing) | Employees of Polish academic or scientific institutions with an active PLGrid affiliation | up to 1 000 000 GPU-hours | 1 year | — | Closed (call opens twice a year; PLL/2026/11 took applications until 28 September 2026 and the next call is not announced yet; apply in the PLGrid Portal) | — |
| [LUMI test grants for Polish scientists](https://guide.plgrid.pl/en/portal-for-science/grants/lumi/test) | Employees of a scientific institution registered in the PLGrid Portal | 1,000 GPU-hours | 1 month | — | Continuous (apply in the PLGrid Portal (LUMI test access)) | Any time |

### Portugal

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [InovIA vouchers](https://www.fct.pt/en/financiamento/programas-de-financiamento/computacao/inovia-vouchers-para-inovacao/) | Startups, SMEs and public or private entities in Portugal; pre-commercial innovation projects, non-profit purposes only; at least 50% of vouchers for startups and SMEs | 250 (plus 50,000 CPU hours and 10 TB storage) | 3 months; resources can be increased after evaluation | validation within 5 business days; start within 3 months of approval | Open (first come, first served, until capacity is reached) | Any time |
| [FCT Advanced Computing Projects, A0 and A1](https://www.fct.pt/en/concursos/concurso-de-projetos-de-computacao-avancada-7-ed-a0-a1-lote-b-/) | R&D institutions, non-profits, companies (pre-competitive R&D only) and individuals active in Portugal | A0 250, A1 1,000 GPU hours | A0 3 to 6 months, A1 3 to 12 months | — | Open (7th edition, apply on myFCT; technical check only, first come, first served; later rounds open only if resources remain) | 2027-01-19 17:00 (time zone not stated) |
| [FCT Advanced Computing Projects, A2 and A3](https://www.fct.pt/en/concursos/concurso-de-projetos-de-computacao-avancada-7-ed-a2-a3-lote-b-via-rapida/) | R&D institutions, non-profits, companies (pre-competitive R&D only) and individuals active in Portugal; experienced teams; fast track needs a scientific evaluation from the last three years | A2 1,000, A3 50,000 GPU hours | A2 3 to 6 months, A3 3 to 12 months | — | Open (7th edition, apply on myFCT; the round ending 16 Mar 2027 also has an integral track with external review; later rounds open only if resources remain) | 2027-01-19 17:00 (time zone not stated) |

### Romania

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [RO AI Factory](https://eurohpc-ju.europa.eu/romania_en) | Not stated yet | not published yet | not published yet | — | Upcoming (no way to apply yet; plans to acquire an AI-optimised supercomputer) | — |

### Slovakia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Standard HPC Access (Devana and Perun)](https://hpc.sav.sk/pre-pouzivatelov/vyzvy-pre-projekty/) | Researchers from Slovak public universities and the Slovak Academy of Sciences, and public administration bodies; civil, non-commercial open science only | not stated | 1 year | about 2 weeks after the deadline | Upcoming (three rounds in 2027; call 1/27 opens on 7 January; the 2027 plan is on the Slovak page only; call 3/26 shared 83 220 Devana and 800k Perun GPU-hours) | 2027-02-04 |
| [Testing and Benchmarking Access (Devana and Perun)](https://hpc.sav.sk/en/for-users/calls-for-hpc-projects/) | Researchers from Slovak public universities and the Slovak Academy of Sciences, and public administration bodies; civil, non-commercial open science only | 780 GPU-hours on Devana and 780 on Perun | max. 6 months | within 2 weeks | Continuous (apply at any time through the User Portal) | Any time |

### Slovenia

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Slovenian AI Factory (SLAIF)](https://eurohpc-ju.europa.eu/ai-factories/slovenia_en) | Not stated yet | not published yet | not published yet | — | Upcoming (EuroHPC lists the service start as 'NA'; new supercomputer near Maribor) | — |
| [SLING Test and Development Access](https://www.sling.si/en/calls-for-open-access-and-use-of-resources/) | Users entitled to the ARNES network (Slovenian academia and state bodies) and R&D centres of companies in Slovenia, for research only | test: 400 GPU node-hours on Vega or Arnes, 800 on Leonardo; development: 1,000 and 2,000 | test 3 months, development 12 months | within 1 week | Continuous (permanently open calls; apply with the online form) | Any time |
| [SLING Regular and Large Research Access](https://www.sling.si/en/calls-for-open-access-and-use-of-resources/) | Users entitled to the ARNES network (Slovenian academia and state bodies) and R&D centres of companies in Slovenia, for research only | regular: up to 25,000 GPU node-hours on Vega, 10,000 on Arnes; large: 25,000 or more | 12 months, renewable to 2 years | results within 1 month (regular) or 2 months (large) of the deadline | Open (deadlines in 2026 were 1 March, 1 July and 1 November; 2027 dates are not published yet) | Not yet published |
| [SLING pilot access for business](https://www.sling.si/pilotni-projekt/) | Employees of companies of any size and entrepreneurs, for pilot testing only | up to 400 GPU node-hours | max. 3 months | answer within 1 week | Continuous (permanently open call; online form (in Slovenian); one approved pilot per applicant a year) | Any time |

### Spain

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [BSC AI Factory One-Stop Shop](https://bsc-aifactory.eu/) | Startups, SMEs, public bodies and researchers; main focus on companies in Spain, Portugal, Türkiye and Romania; fully funded | not stated | not stated | — | Open (pilot requests through the contact form; free GPU access for startups and SMEs goes through the EuroHPC AI Factories calls) | Any time |
| [1HealthAI Factory](https://eurohpc-ju.europa.eu/spain-1health-ai_en) | Not stated yet | not published yet | not published yet | — | Upcoming (no way to apply yet; focus on human, animal and environmental health) | — |
| [RES competitive call (HPC and AI activities)](https://www.res.es/en/services/access-and-calls) | Researchers from Spanish and European institutions; a separate innovation call on the same calendar takes companies (including spinoffs and SMEs) and Spanish public bodies | not stated | 6 months; can be continued | — | Open (two periods a year, starting about 1 Jun and 1 Dec; apply on the RES Intranet; universities do not pay, some industrial use may be charged) | 2027-03-02 |
| [RES fast-track access](https://www.res.es/en/services/fast-track-access) | Applicants holding a public national (Spain) or European grant; the team must include researchers from EU institutions, especially Spanish ones | fixed limit per machine | up to the end of the current six-month period | about 2 weeks | Continuous (no deadline, evaluated weekly; one activity per grant; RES asks not to apply in the last month of a period) | Any time |

### Sweden

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [Sweden AI Factory application support](https://swedenaifactory.se/all-services/access-to-compute-resources/) | Organisations that need national or European compute; the factory helps choose the call and prepare the application | through the EuroHPC AI Factories calls (Playground to Large Scale) or national calls | depends on the call | depends on the call | Open (advice and onboarding through the contact form; no own allocation) | Any time |
| [NAISS Small Compute](https://user.naiss.se/allocations/small/) | PhD students and above with at least a 20 percent appointment at a Swedish university or research institution. | up to 500 GPU-h/month on Arrhenius GPU | not stated | within a week | Open (Apply in SUPR; processed weekly. The 2026 round takes proposals until midnight on 31 Dec 2026; the 2027 round opens in the first days of 2027.) | 2026-12-31 24:00 (time zone not stated) |
| [NAISS Medium Compute](https://user.naiss.se/allocations/medium/) | Assistant professors and above with at least a 60 percent appointment at a Swedish university or research institution. | up to 5,000 GPU-h/month on Arrhenius GPU | not stated | monthly decisions; proposals sent by 2026-12-31 are decided before 2027-02-01 | Open (Apply in SUPR; processed monthly. The 2026 round closes at New Year; the 2027 round opens in the first days of 2027.) | 2026-12-31 |
| [NAISS Large Compute](https://supr.naiss.se/round/spring2027large/) | Assistant professors and above at an eligible Swedish institution who have already led a NAISS Medium project or similar. | not stated | not stated | — | Upcoming (Two rounds a year. The Spring 2027 round opens in March 2027 in SUPR; no deadline published yet.) | — |
| [Berzelius](https://hpc.pages.naiss.se/user-documentation/berzelius-docs/access/) | Swedish academic research projects connected to a Wallenberg Foundation. | default 240 GPU-hours/month; up to 28,800 (A100) or 11,520 (H200) GPU-hours/month | not stated | about a week for default size; larger requests reviewed monthly | Open (Apply in SUPR. The 2026 round takes proposals until midnight on 31 Dec 2026; the 2027 round opens in the first days of 2027. The machine is a donation from the Knut and Alice Wallenberg Foundation.) | 2026-12-31 24:00 (time zone not stated) |

### Switzerland

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [CSCS Production Projects](https://www.cscs.ch/user-lab/allocation-schemes/production-projects) | At least a postdoctoral position at an academic institution; applicants outside Switzerland must show a clear need for GPUs | more than 8,000 and fewer than 250,000 node hours | 1 year (multi-year for professors) | May round starts 1 October 2027 | Open (two rounds a year through projectoffice.cscs.ch; May round starts 1 October 2027) | 2027-05-19 17:00 CEST |
| [CSCS CHRONOS call](https://www.cscs.ch/user-lab/allocation-schemes/chronos-tier-0-projects) | Researchers at academic institutions and research institutes; international applicants must show a clear need for GPUs | at least 250,000 node hours on Alps (1 million GPU hours) or 1 million GPU hours on LUMI-G | 1 year | allocations start 1 October 2027 | Open (yearly call for Alps; LUMI-G (Swiss share) call may run twice a year) | 2027-05-19 17:00 CEST |
| [CSCS Small Projects](https://www.cscs.ch/user-lab/allocation-schemes/small-projects) | Swiss user community, at least a postdoctoral position at an academic institution, no current CSCS allocation | up to 8,000 node hours | up to 1 year | may be approved within 2 months | Continuous (any time while the call is open, through projectoffice.cscs.ch; subject to available resources) | Any time |
| [Swiss AI Initiative: Small Projects](https://www.swiss-ai.org/compute-grants) | Teams with at least one permanent or tenure-track researcher at a recognised Swiss research institution; company partners cannot use the compute themselves | up to 32,000 GPU hours | 6 months | about 6 weeks | Continuous (monthly rolling review; the next Large Projects call opens in late February 2027) | Any time |
| [Swiss AI Initiative: Flagship Projects](https://www.swiss-ai.org/compute-grants) | not stated | more than 1 million GPU hours | not stated | — | Upcoming (pre-proposals 4 January - 1 February 2027; shortlisted teams are then invited to send a full proposal) | 2027-02-01 |

### Türkiye

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [MareNostrum 5 national access (Türkiye)](https://indico.truba.gov.tr/event/166/) | Researchers living in Türkiye and affiliated with a Türkiye-based university, research centre, public institution, SME, startup or company; open R&D at TRL 1 to 4 | not stated | 3 to 12 months | evaluation takes 15 business days | Open (online form until 31 Dec 2027; cut-offs on the 6th and 20th of each month; earlier supercomputer experience expected) | 2027-01-06 |

### United Kingdom

| Route | Who can apply | GPU hours | Duration | Speed | Status | Next cut-off |
|---|---|---|---|---|---|---|
| [AI Research Resource (AIRR) Rapid Access](https://www.ukri.org/opportunity/isambard-ai-and-zenith-airr-supercomputers-rapid-access-route/) | UK-registered micro, small or medium-sized businesses with a Companies House number, for early-stage AI product development. | up to 20,000 GPU hours | up to 3 months | up to 2 months after submission | Continuous (Apply any time through UKRI; no closing date. Compute only, no funding; any gap between project costs and the compute award must be funded by the company.) | Any time |
| [AI Research Resource (AIRR) Gateway](https://www.ukri.org/opportunity/access-to-isambard-ai-and-zenith-airr-supercomputers-gateway-route/) | UK-based researchers from academia, industry (any company size), the NHS, public sector research bodies and other UK organisations. | up to 10,000 GPU hours | up to 3 months | target maximum 2 months from submission | Continuous (Apply any time through UKRI; no closing date. Reviews are normally monthly. Compute only, no funding.) | Any time |
| [Sovereign AI compute (AIRR for startups)](https://www.sovereignai.gov.uk/compute-strategic-assets) | High-potential UK AI startups with substantive AI research and development in the UK. | up to 1 million GPU hours per startup | not stated | — | Closed (Initial round closed; the page gives no date for another round.) | — |
| [DiRAC Seedcorn Time](https://dirac.ac.uk/getting-access/) | Researchers who want to try HPC, test or benchmark codes on DiRAC, which serves UK theory and modelling in astronomy, particle and nuclear physics. | up to 1,000 GPU hours | up to 3 months | decision within about 1 week | Continuous (Apply any time with the seedcorn form. The larger yearly RAC call is closed at the moment.) | Any time |

Last reviewed: 2026-12-30. Always confirm on the official page before applying.
<!-- routes:end -->

## Add the cut-offs to your calendar

<!-- calendar:start -->
Every cut-off and closing date in the table, as a calendar that updates itself:

- [Add to Google Calendar](https://calendar.google.com/calendar/r?cid=webcal%3A%2F%2Fnvalekseev.github.io%2Fhpc-gpu%2Fcutoffs.ics)
- [Add to Apple Calendar or Outlook](https://nvalekseev.github.io/hpc-gpu/): opens a page with a button for each app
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

Found a mistake or a missing route? [Fill in the short form](https://github.com/nvalekseev/hpc-gpu/issues/new?template=route-correction.yml);
no code needed. To fix it yourself:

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

Code: [MIT](LICENSE). Data in `data/` and the calendar feed: [CC BY 4.0](data/LICENSE), so reuse it freely
with credit and a link to this repository. The page copies in `data/snapshots/` belong to their publishers.
