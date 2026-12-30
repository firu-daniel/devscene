# Scene integration layer research — shared brief

Research only (issue #497). **Nothing under `plugin/`, `cli/`, `graphscene/`, `devscene-flow-host/`, `docs-retrieval-service/`, `schemas/` or anywhere else changes**, and no agent commits. Each research agent writes exactly one file in `docs/scene-integration-layer-research/`, named by its fork below. A synthesis, `docs/scene-integration-layer-research/README.md`, is written after the forks are reviewed and revised.

The working copy is the sibling checkout `../devscene-chore_scene_integration_layer_research` (beside the main checkout), on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. Read and write only there. Issue #497 (`gh issue view 497`) is the task; read it in full first.

## The question

Two questions, now that script-driven planning runs on GraphScene (#424, #495):

1. **Is GraphScene enough of a generic flow-graph library** next to what comparable libraries offer, and which gaps would adopters actually miss?
2. **Where should the free / paid line sit across the Scene suite**, and in particular could the layer that links DevScene to the Scene packages (`devscene-flow-host`, grown into a bridge) be the closed part of a paid team package, instead of the governance-only team layer decided in `docs/paid-team-layer-research.md` on 2026-11-24?

## Framing given by the maintainer, to be taken as settled

- **Any outcome is acceptable, including none of the paid ones** (2026-11-29). Do not invent or stretch a claim to find or favour a monetisation plan for its own sake. Valid conclusions include:
  - **no workable way to monetise**, given the constraints;
  - **everything open source, with teams and enterprises bound by a licence that requires payment**. Say how that could work at all, when any single person can clone or fork the repository, rename it and offer everything free to teams or to their own company;
  - **everything open source and free to everyone, funded by GitHub Sponsors and donations**. This may still be best: it needs individual users to star the repositories, and visible forks are themselves promotion.
  Every option, these included, is judged on the same evidence. Where the evidence is thin, say so rather than pick a winner.
- **No hosted products** (`docs/paid-team-layer-research.md` → `## Decision (maintainer, 2026-11-24)`). Anything paid runs on the customer's machines and Actions.
- **Studio stays fully open source** for SignPath signing, and reaches team features only through CLI verbs.
- **Anthropic's terms bound any paid feature that touches how Claude is called** (the same document, `### F2. Anthropic's terms bound every paid idea`).
- **Public visibility**: say what each option does to what stays visible and usable for free. ~~The job search ranked above revenue.~~ **Reversed in round 3 (R3.6).**
- **Code already released or public under Apache-2.0 stays free** in those versions. 0.7.x on npm ships branch statistics, run analytics and retrieval; `devscene-flow-host` and `graphscene` are public on `dev` but in no npm release yet.

## Round 3 rulings (maintainer, 2026-11-29, after the round 2 synthesis)

Rounds 1–2 judged the suite as it is today. Round 3 corrects that scope. Where a ruling below conflicts with the settled framing above, the ruling wins.

- **R3.1: judge the full suite as if it were built.** The suite is:
  - GraphScene;
  - RagScene;
  - TraceScene;
  - a run-analytics package;
  - the team features `docs/paid-team-layer-research.md` → `### The free / paid line` lists: roles, permissions, approvals, budgets, audit, and analytics across branches, repositories and team members;
  - DevScene Studio, complete and running.

  Treat every part as existing and working. `devscene-flow-host`, or a successor package, is to be judged as **the bridge**: the custom linkage of all those packages into DevScene. It is not only GraphScene's host as it stands today. For every package, also ask what else could go into it that would help it earn.
- **R3.2: DevScene and the flow host may be agent builders.** Judge whether they already are one, or could become one, and what that changes commercially.
- **R3.3: the earlier decisions are open to reconsideration.** They are not binding constraints, and the maintainer may have been wrong in them. This covers:
  - `docs/paid-team-layer-research.md`, including **no hosting**;
  - `docs/second-runtime-port-decision.md`;
  - `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`.

  Hosting may turn out to be the one thing that attracts payment. Weigh it on the evidence; the old reasons against it (one person, cost, legal exposure, breaches, Anthropic's terms) become risks to weigh, not vetoes.
- **R3.4: relicensing is possible.** If a different licence is needed, the maintainer could rewrite or remove the repository's history, or delete the repository and start again. Say what that does and does not achieve legally and practically. Released packages and existing clones or forks are part of that question.
- **R3.5: new scenarios to research.**
  - An **acquisition** of DevScene or the whole suite: when and how this usually happens for software products and developer tools, and what the suite would have to be for a buyer to want it.
  - **Everything open source and free, with the maintainer earning from setting it up for companies.**
  - **Market demand**: whether companies are looking for such a product, and whether people are building custom solutions instead, given that DevScene adapts to the adopter's project.
- **R3.6: revenue now comes first; the job search is secondary.** The workload and time invested matter, so the research should also show where to stop if no revenue comes. Do not frame options by a job-search or showcase goal.

- **R3.7: DevScene has barely been promoted** (maintainer, 2026-11-29). The only promotion so far is two dev.to articles, which drew few readers, and posting there is paused. Read today's 2 stars, 2 forks and low downloads as **the absence of promotion, not as tested and rejected demand**. A route whose success hinges on an audience should be judged on what promotion would take, not ruled out on today's numbers.
- **R3.8: rough odds of earning, per route.** A last fork gives a rough, explicitly judgemental probability, in percentages, that each route earns revenue. The forks hold real, checked data: prices and tiers of comparable products, named precedents with published revenue, acquisitions, licence and legal texts, in-house builds and competitors. That data is survivor-heavy. What no public source gives is the step from "comparable tools earn this way" to "DevScene would": the share of users who pay, the share of a solo maintainer's income that comes from services, and willingness to pay for this niche. Anchor each estimate to the sourced numbers, and state the gap a test with real companies would close. The numbers remain judgements, with their reasoning and range, and are not presented as measurements.

## The forks

Round 1 runs forks 01–04 in parallel. Round 2 runs fork 05 with the reviewed round 1 files as input. Round 3 runs forks 06–11 in parallel, under the round 3 rulings, then fork 12 over all of them. The synthesis is then rewritten over all twelve.

| File | Round | Fork | Main sources |
|---|---|---|---|
| `01-graphscene-comparison.md` | 1 | GraphScene against LangGraph, `pydantic-graph`, LlamaIndex Workflows, Burr, CrewAI Flows and Temporal: each capability in #497's lead list, both directions; every gap sorted into adopt / build later / out of scope, weighted by what adopters would miss. Re-check `docs/second-runtime-port-decision.md`. | The web (official docs, source, registries) plus `graphscene/` |
| `02-flow-host-module-map.md` | 1 | Every module under `devscene-flow-host/src/devscene_flow_host/` classified generic (belongs in GraphScene) or DevScene's own, with the reason; what DevScene's free flows depend on today; what a bridge would link (RagScene, a TraceScene, run analytics, #494's run summary); which other parts of `cli/` and `plugin/` could stand alone as packages. Re-check `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`. | This repository only. No web. |
| `03-open-core-precedents.md` | 1 | How comparable projects draw the free / paid line, where the paid part is an integration or bridge rather than governance (LangChain/LangGraph Platform/LangSmith, Langfuse `ee/`, Prefect, Temporal, Dagster, Sidekiq, others found), restricted to setups that run without hosting. Also the evidence on the alternatives: forks and renames of relicensed or open-core projects (what happened to the original's revenue), and what GitHub Sponsors and donations realistically yield for a solo maintainer of developer tools, and what stars and forks do for visibility. | The web |
| `04-licensing-delivery-constraints.md` | 1 | Licence mechanics and enforcement: Apache-2.0's irrevocable grant, source-available licences (BSL, FSL, Elastic, PolyForm, commercial-with-source), what each actually stops when anyone can fork and rename, and what really enforces in practice (trademark, support, updates, key checks). Private delivery to paying teams with source open to them (option B, the Sidekiq pattern): licence, trust, evaluation, maintainer effort. The constraints the closed-bridge idea runs into (#497 lead "The constraints the closed-bridge idea runs into"), each answered. A customer-run Postgres for GraphScene and RagScene: hosting risk and the packages' own security and maintenance load. | The web plus this repository |
| `05-free-paid-lines.md` | 2 | Every option side by side: #497's options 1–3, the five "more options" in #497, and the three outcomes in the framing above (no monetisation, licence-required payment, all free with sponsorship). For each: what a team would pay for, what a solo developer gets free, cost to build and maintain, what forking does to it, what it does to the showcase. How the chosen line would apply to features not yet built. | Forks 01–04 and their reviews, `docs/paid-team-layer-research.md`, this repository; the web only to fill a gap they leave |
| `06-suite-as-built.md` | 3 | R3.1, R3.2: the full suite as if built, with the bridge linking every package into DevScene. For each package: what it is, its free capability against comparable products, and what more could go in that would earn. For the bridge: the cross-package experience only the bridge gives, and whether it is worth paying for. The team features, one by one. DevScene and the flow host as an agent builder. The free / paid line re-derived under this assumption. | The web plus this repository, the Studio repository (`firu-daniel/devscenestudio`, `gh`), `docs/rag-extraction-research/` |
| `07-hosting-reconsidered.md` | 3 | R3.3 on hosting: every hosted offering the suite could have, for example hosted runs, team sync or a control plane for Studio, hosted TraceScene, run analytics, RagScene, or the bridge as a service. For each: what customers of comparable dev tools pay for hosting, what it costs and risks a solo EU maintainer to run (infrastructure, GDPR, security, liability, support), and Anthropic's terms for a hosted product that calls Claude or launches Claude Code. Whether hosting is the one thing that earns. | The web plus this repository |
| `08-services-setup.md` | 3 | R3.5: everything open and free, with the maintainer earning by setting it up, integrating it and adapting it for companies. Precedents of solo or tiny-team maintainers selling setup, integration and retainers on their own open-source tool; how they find clients; rates and packaging, all sourced; what the suite needs in order to sell this way; how it combines with other routes. | The web |
| `09-acquisition.md` | 3 | R3.5: acquisitions and acqui-hires of open-source developer tools and AI-agent tooling, especially recent and solo or small-team cases. When they happen, what buyers look for (users, stars, revenue, team, clean IP and licence, contributor agreements, strategic fit), typical shapes and sizes where sourced, and what the suite would have to be or show for a buyer to want it. How each licence or hosting route helps or hurts that. | The web |
| `10-market-demand.md` | 3 | R3.5: is there demand? Companies seeking an autonomous delivery harness or agentic SDLC tooling (job posts, RFPs, vendor case studies, surveys, forum threads). Who builds custom in-house solutions instead, and why. Who competes, open source or commercial, and what they charge. How DevScene's adapt-to-the-project approach compares. Evidence only. | The web |
| `11-relicensing-and-past-decisions.md` | 3 | R3.3, R3.4: what relicensing achieves. That covers rewriting or deleting history, or a new repository: the existing clones and forks, the npm releases, contributor rights and Apache's irrevocable grant. Which licences would suit each route that forks 06–10 find worth having. The three earlier documents, re-examined claim by claim as possibly wrong: what holds, what does not, and what was a preference rather than a finding. | The web plus this repository |
| `12-revenue-odds.md` | 3 (last) | R3.8: every route from forks 05–11, alone and in the combinations worth having, gets a rough probability of earning revenue at stated thresholds within a stated time and effort budget. Thresholds, for example: any paying customer; covers costs; a part-time income; a full income. For each estimate: a range, the reasoning, the evidence it leans on (cited to the forks), what would move it, and the cheapest test with companies that would firm it up. R3.7 applies: today's numbers reflect no promotion. All estimates are labelled Inference. | Forks 01–11 and their reviews |

## Rules for every fork file

- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it — give the URL, or `path:line` / `path → ## heading` for this repository), **Inference** (your own conclusion), **Unverified** (only secondary sources say it, no source checked states it, or sources disagree). Mark every Unverified claim.
- **No claim without a source or an Inference label.** A commercial claim (revenue, conversion, adoption, sponsorship income) with no source is not written at all. "No evidence found" is a valid finding; say what you searched.
- Cite this repository by `path:line` or `path → ## heading`. Cite the web by URL, with the date retrieved (2026-11-29) stated once in the method section.
- Prefer primary sources. Mark a secondary source (blog, aggregator, AI summary) as such.
- No marketing tone. Plain, short sentences. Tables where they compare things.
- Length: about 2 000 – 4 000 words. Dense beats long.
- End with `## Open questions` (what a hands-on test or the maintainer must settle) and `## Fork verdict` (3–8 sentences: what this fork recommends, and how sure it is).

## Fixed opening

```
# Scene integration layer research — <fork title>
**Who reads this:** … **It owns:** … **It does not own:** …
## How this was researched   (date, route, sources, the three kinds of statement)
```
