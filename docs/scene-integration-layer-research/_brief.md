# Scene integration layer research — shared brief

Research only (issue #497). **Nothing under `plugin/`, `cli/`, `graphscene/`, `devscene-flow-host/`, `docs-retrieval-service/`, `schemas/` or anywhere else changes**, and no agent commits. Each research agent writes exactly one file in `docs/scene-integration-layer-research/`, named by its fork below. A synthesis, `docs/scene-integration-layer-research/README.md`, is written after the forks are reviewed and revised.

The working copy is `/Users/daniel/Work/devscene-chore_scene_integration_layer_research`, on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. Read and write only there. Issue #497 (`gh issue view 497`) is the task; read it in full first.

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
- **The maintainer's wider goal**: the suite is also a public showcase of the maintainer's work (they are job-searching; revenue is secondary to that). Say what each option does to what stays visible and usable for free.
- **Code already released or public under Apache-2.0 stays free** in those versions. 0.7.x on npm ships branch statistics, run analytics and retrieval; `devscene-flow-host` and `graphscene` are public on `dev` but in no npm release yet.

## The forks

Round 1 runs forks 01–04 in parallel. Round 2 runs fork 05 with the reviewed round 1 files as input.

| File | Round | Fork | Main sources |
|---|---|---|---|
| `01-graphscene-comparison.md` | 1 | GraphScene against LangGraph, `pydantic-graph`, LlamaIndex Workflows, Burr, CrewAI Flows and Temporal: each capability in #497's lead list, both directions; every gap sorted into adopt / build later / out of scope, weighted by what adopters would miss. Re-check `docs/second-runtime-port-decision.md`. | The web (official docs, source, registries) plus `graphscene/` |
| `02-flow-host-module-map.md` | 1 | Every module under `devscene-flow-host/src/devscene_flow_host/` classified generic (belongs in GraphScene) or DevScene's own, with the reason; what DevScene's free flows depend on today; what a bridge would link (RagScene, a TraceScene, run analytics, #494's run summary); which other parts of `cli/` and `plugin/` could stand alone as packages. Re-check `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`. | This repository only. No web. |
| `03-open-core-precedents.md` | 1 | How comparable projects draw the free / paid line, where the paid part is an integration or bridge rather than governance (LangChain/LangGraph Platform/LangSmith, Langfuse `ee/`, Prefect, Temporal, Dagster, Sidekiq, others found), restricted to setups that run without hosting. Also the evidence on the alternatives: forks and renames of relicensed or open-core projects (what happened to the original's revenue), and what GitHub Sponsors and donations realistically yield for a solo maintainer of developer tools, and what stars and forks do for visibility. | The web |
| `04-licensing-delivery-constraints.md` | 1 | Licence mechanics and enforcement: Apache-2.0's irrevocable grant, source-available licences (BSL, FSL, Elastic, PolyForm, commercial-with-source), what each actually stops when anyone can fork and rename, and what really enforces in practice (trademark, support, updates, key checks). Private delivery to paying teams with source open to them (option B, the Sidekiq pattern): licence, trust, evaluation, maintainer effort. The constraints the closed-bridge idea runs into (#497 lead "The constraints the closed-bridge idea runs into"), each answered. A customer-run Postgres for GraphScene and RagScene: hosting risk and the packages' own security and maintenance load. | The web plus this repository |
| `05-free-paid-lines.md` | 2 | Every option side by side: #497's options 1–3, the five "more options" in #497, and the three outcomes in the framing above (no monetisation, licence-required payment, all free with sponsorship). For each: what a team would pay for, what a solo developer gets free, cost to build and maintain, what forking does to it, what it does to the showcase. How the chosen line would apply to features not yet built. | Forks 01–04 and their reviews, `docs/paid-team-layer-research.md`, this repository; the web only to fill a gap they leave |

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
