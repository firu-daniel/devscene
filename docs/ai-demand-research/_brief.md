# AI demand research — shared brief

Research only. **Nothing outside `docs/ai-demand-research/` changes**, and no agent commits. Each research agent writes exactly one file in `docs/ai-demand-research/`, named by its fork below. A synthesis, `docs/ai-demand-research/README.md`, is written after the forks are reviewed and revised.

The working copy is the sibling checkout `../devscene-chore_ai_demand_research` (beside the main checkout), on branch `chore_ai_demand_research`, cut from `dev`. Read and write only there. The layout follows `docs/scene-integration-layer-research/` (read its `_brief.md` and `README.md` → `## How this was researched` for the shape, not for content).

## The question

**What do AI start-ups and small teams build where there is demonstrated demand — paying individual clients (consumers, prosumers, freelancers) or enterprise clients (companies of any size)?** Demand means evidence that someone pays or commits budget: revenue, ARR, paid users, contracts, budgets in surveys, procurement, job posts for the work. Funding, hype, downloads and stars are weaker signals and are labelled as such.

## Framing given by the maintainer, to be taken as settled

- **Revenue first** (2026-11-29). The maintainer is one developer in the EU (Romania) who built the Scene suite (DevScene, an autonomous Claude Code delivery harness; GraphScene, RagScene, TraceScene, Studio; `docs/scene-integration-layer-research/README.md`) and scenewise, a self-hosted video-understanding service. The research is for deciding what, if anything, is worth building or selling. Do not frame anything by a job-search or portfolio goal.
- **Any outcome is acceptable**, including "the demand is real but served by funded companies and model vendors, and nothing here fits a small team". Do not stretch evidence to find an opportunity.
- **Survivorship.** Published revenue figures come from winners. Say so where it matters, and look for failures, shut-downs and churn as hard as for successes.
- **Start-ups and small teams** is the focus: seed to Series B companies, bootstrapped products, and teams of 1–20. Large labs and big tech appear only as the competition or the platform that absorbs a category.

## The forks

Round 1 runs forks 01–07 in parallel. Forks 01–06 start from the supply side (what start-ups and small teams build and earn from); fork 07 starts from the other end (what buyers ask for and pay for) and does not read forks 01–06, so that it is not anchored on them. Round 2 runs fork 08 over the reviewed round 1 files. The synthesis is then written over all eight, and holds a section on where supply and demand differ.

| File | Round | Fork | Main sources |
|---|---|---|---|
| `01-revenue-leaders.md` | 1 | Which AI start-up categories earn the most, by published revenue: ARR and growth of named start-ups (coding, legal, medical scribing, support, search, voice, creative, sales, finance), the fastest-to-revenue lists, revenue per employee, gross margins where stated. A category table ranked by revenue evidence, separating revenue from valuation. | The web (company posts, founder interviews, investor reports, reputable press) |
| `02-enterprise-demand.md` | 1 | What enterprises (large and SMB) actually pay for: survey data on AI budgets and use cases (Menlo Ventures, a16z CIO surveys, Gartner, McKinsey, Bain, Ramp/Brex spend data and others found), build vs buy, pilot-to-production rates, procurement blockers (security, compliance, EU AI Act, data residency), which use cases show ROI and which stall. Which vendors win: start-ups or incumbents. | The web |
| `03-individual-demand.md` | 1 | What individuals pay for: consumer and prosumer AI apps with published revenue (a16z top consumer apps, app-store revenue data, Sensor Tower / Appfigures reports), subscription retention and churn in AI apps, which categories (companionship, photo/video, education, productivity, health, writing, coding for non-developers) earn, and what price points hold. | The web |
| `04-small-team-precedents.md` | 1 | Named bootstrapped, solo and tiny-team (1–20) AI products with published revenue (MRR/ARR on founder posts, Indie Hackers, verified-revenue sites such as TrustMRR or Open Startup pages): what they build, who buys, how they found the first customers, how long it took, what moat they claim, and how many died or were absorbed. Tag each as individual or business buyer. Mark self-reported figures as such. | The web |
| `05-services-and-implementation.md` | 1 | Demand for AI work sold as services to companies: AI automation agencies, implementation and integration consultancies, forward-deployed engineering, fractional AI roles, freelance marketplaces (Upwork, Toptal, Malt and EU equivalents) with job volumes and rates for AI agents, RAG, voice agents, workflow automation; productised services. What SMBs ask for, at what price, and how much is a durable business vs a gold rush. | The web |
| `06-saturation-and-failure.md` | 1 | Where AI start-ups failed or got squeezed: wrapper companies killed by model-vendor features, shut-downs and fire sales of 2024–2026 (named, with reasons where stated), categories now dominated by the labs or big tech, churn and "AI tourist" retention data, price compression from model costs, and which defences (data, workflow depth, distribution, regulated verticals, on-prem) the evidence says held. | The web |
| `07-demand-side.md` | 1 | Starts from the buyer, not the builder: what AI products and services individuals and companies ask for and pay for, whoever supplies them (start-ups, incumbents, labs, agencies, freelancers, in-house teams). Sources of stated demand: buyer surveys of wanted capabilities and unmet needs, RFPs and public tenders (TED for the EU, SAM.gov and others), freelance and job-post volumes by task, search and keyword trends, forum and community asks (Reddit, HN, industry forums), app-store reviews and feature requests, and spend data by category. A ranked list of demand pockets by strength of evidence, each with who supplies it today and how well (served, under-served, unserved). Name pockets where demand is stated but nobody has shipped a product that wins, and pockets where buyers want a service or a person rather than a product. | The web |
| `08-fit-and-odds.md` | 2 | First, a section **Supply against demand**: where fork 07's demand pockets and forks 01–06's built categories differ — demand with little supply, supply with little paid demand, and demand met by services rather than products. Then maps forks 01–07 onto a one-person EU developer with the assets above: for each demand pocket the forks found, what it takes to enter (capital, sales, compliance, team size, time to first revenue), whether a solo or tiny team has a sourced precedent there, and whether the maintainer's existing code (DevScene, RagScene, scenewise, GraphScene) is an advantage, irrelevant or a distraction. A rough, explicitly judgemental probability of a first paying customer and of part-time income (about €1,500 a month) within 12 and 24 months, per pocket, labelled Inference, with the cheapest test that would firm each up. Read `docs/scene-integration-layer-research/README.md` and `12-revenue-odds.md` for the suite's own odds and do not repeat that work; compare against it. | Forks 01–06 and their reviews; this repository; the web only to fill a gap they leave |

## Rules for every fork file

- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it — give the URL, or `path:line` / `path → ## heading` for this repository), **Inference** (your own conclusion), **Unverified** (only secondary sources say it, a figure is self-reported with no check, no source checked states it, or sources disagree). Mark every Unverified claim.
- **No claim without a source or an Inference label.** A commercial number (revenue, ARR, users, rates, conversion, budget) with no source is not written at all. "No evidence found" is a valid finding; say what you searched.
- Cite the web by URL, with the date retrieved (2026-11-29) stated once in the method section. Give each figure's own date: an ARR from 2024 is not today's.
- Prefer primary sources (company posts, filings, founder posts, survey publishers). Mark a secondary source (press, aggregator, blog, AI summary) as such. Press figures attributed to "people familiar" are Unverified.
- No marketing tone. Plain, short sentences. Tables where they compare things.
- Length: about 2 000 – 4 000 words. Dense beats long.
- End with `## Open questions` (what a test with real buyers or the maintainer must settle) and `## Fork verdict` (3–8 sentences: what this fork finds, and how sure it is).

## Fixed opening

```
# AI demand research — <fork title>
**Who reads this:** … **It owns:** … **It does not own:** …
## How this was researched   (date, route, sources, the three kinds of statement, searches that found nothing)
```

## After the review

Each fork is reviewed under [`_review_brief.md`](_review_brief.md) into `reviews/<same file name>`. The fork's author then revises the file and appends `## Review response`: one line per finding, saying applied, applied in part (how) or not applied (why).
