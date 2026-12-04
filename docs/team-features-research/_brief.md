# Team features research — shared brief

Research only. **Nothing outside `docs/team-features-research/` changes**, and no agent commits. Each research agent writes exactly one file in `docs/team-features-research/`, named by its fork below. A synthesis, `docs/team-features-research/README.md`, is written after the forks are reviewed and revised.

The working copy is `/Users/daniel/Work/devscene-chore_team_features_research`, on branch `chore_team_features_research`, cut from `dev`. Read and write only there; never read or write the main checkout `/Users/daniel/Work/devscene` (it may sit on another branch). The Studio repository is checked out read-only at `/Users/daniel/Work/devscenestudio` (also `firu-daniel/devscenestudio` on GitHub, readable with `gh`); never write to it.

## The question (maintainer, 2026-12-04)

**Where do team features live: in the DevScene harness, in DevScene Studio, split between them, or delegated to GitHub; and what does each placement mean for revenue and licensing?** Team features are: roles (developer, lead, manager, admin), permissions (who may start, approve, pause, resume, review or cancel a run, on which repositories), approval flows (a run, or an Issue, waits until a role approves it), shared policy across repositories, budgets per member or repository, combined analytics, audit export, and the role-dependent board layout Studio issue #28 describes.

This is both a **revenue question** and a **technical and architectural decision that has to be made now**: Studio's board is being built (`gh issue view 29 --repo firu-daniel/devscenestudio`), and Studio issue #28 (`gh issue view 28 --repo firu-daniel/devscenestudio`) proposes to record that "board columns, card placement and every team feature (roles, permissions, approval flows) are owned by Studio, not by the DevScene harness. The harness stays a generic developer tool." The maintainer leans that way ("team features look out of place in a dev tool"), but sees that the harness could also store role and permission config. The research tests that lean; it does not assume it.

**One direction the maintainer asks for explicitly:** how the harness behaves **on its own, without Studio**, under each placement. Many adopters will run DevScene from the CLI, the watcher and GitHub Actions with no Studio installed, and runs start from GitHub (labels, mentions, `remote-run.sh`) where no desktop app is present.

**This research is not expected to be definitive on revenue.** Licences stay an open decision, and other revenue paths will likely be pursued later. The architecture recommendation should therefore be one that **keeps the revenue and licence options open** rather than one that bets on a single route.

## Settled framing

- **Revenue first** (2026-11-29). Any outcome is acceptable, including "team features do not sell" or "the harness should own them after all". Do not stretch evidence toward the maintainer's lean.
- **The licence never blocks a route, and every earlier decision yields to a proven revenue path** (`docs/scene-integration-layer-research/README.md` → `## Maintainer rulings (2026-12-03)`, R4.1–R4.3). The 2026-11-30 "suite stays free" decision (`docs/ai-demand-research/README.md` → `### 8.4`) and Studio's current Apache-2.0 licence are costs to weigh, not vetoes. Relicensing either repository is an available lever.
- **No per-run pricing** (R4.3, a thought).
- **Hosting is a weighed risk, not a veto** (`docs/scene-integration-layer-research/07-hosting-reconsidered.md`). Studio is a desktop app that reads `gh` and `git` and has no backend today; say where a placement needs a shared store or a server.
- **Anthropic's terms** bound anything that touches how Claude is called (`docs/paid-team-layer-research.md` → `### F2`).
- **The board-column ownership in #28 is close to decided**: Studio owns the column list and card placement; the harness owns its status enum and what each status means (the `--json` contract). The open part is everything beyond columns: roles, permissions, approvals, policy, budgets.
- **Run state stays in git** (`docs/run-state-record-research/README.md`; maintainer 2026-12-04): a database is at most a Studio read model rebuilt from committed records.
- **Today's adoption is unpromoted** (SIL R3.7).
- Earlier answers to read, not to repeat: `docs/paid-team-layer-research.md` (→ `### The free / paid line`, `### Enforcement without hosting`, `## Delivery options`), `docs/scene-integration-layer-research/README.md` (→ `### 4.3`), `docs/studio-manager-edition-research/README.md` (→ `## 3.`, `## 4.`, `## 11.`), and Studio's `research/architecture-research/07-recommendation.md` and `research/product-startup-research/05-harness-integration.md`. Where this research disagrees with them, say so and why.

## The placements to compare

Every fork uses these names, and may add one it finds:

- **H — harness owns.** Roles, permissions, approvals and policy are config in the harness (`devscene.config.json` or a policy file), enforced by the harness's scripts and workflows; Studio displays and edits them.
- **S — Studio owns.** Roles, permissions and approvals exist only in Studio; the harness knows nothing about them.
- **P — primitives split.** The harness owns small, product-neutral enforcement primitives (for example "who may start a run", "a run waits for an approval signal", statuses), with no notion of roles or columns; Studio owns roles, role-to-permission mapping, approval UX, board layout and team views, and drives the primitives.
- **G — GitHub owns.** Roles and permissions come from GitHub itself (repository roles, teams, CODEOWNERS, environments with required reviewers, rulesets, labels only some roles may apply); the harness reads GitHub signals and Studio reads the same.

## The forks (one round, in parallel)

Forks 01 and 02 start from the two repositories and read the web only for GitHub's own primitives. Fork 03 starts from the web and does not read forks 01, 02 or 04. Fork 04 starts from the web plus the licence material already in this repository.

| File | Fork | Main sources |
|---|---|---|
| `01-enforcement-and-layering.md` | **Where each team feature must be enforced, and so where it can live.** Inventory what the harness already has that is a team feature in all but name: `DEVSCENE_RUN_ACTORS`, who may trigger a run by label or mention (`devscene-trigger.yml`, `devscene-control.yml`, `/devscene:read-mention`), the guards, pause / resume / stop markers, the doctor checks, anything else found; and what Studio has or plans (`columnOf` in `src/shared/domain/run.ts`, its `--json` contract asks, its research 07 §2, §6, §7, its screens). Then, feature by feature (start, approve, pause/resume/cancel, review, budgets, shared policy, analytics, audit, board layout), find the **enforcement point**: the place a run actually starts or changes state. A run started from a GitHub label or mention on Actions never passes through a desktop app, so ask for each feature whether placement S is enforcement or only advisory UI that anyone with repository write access can bypass. State the security consequence of each placement (a permission that lives in Studio only, a config file any committer can edit, a signal any triager can set). Weigh H, S, P and G for each feature and propose the boundary: what the harness must own, what Studio may own, and the contract between them (config keys, statuses, `--json` fields, GitHub signals). Say how this lands against Studio #28 and #29: does #28's "every team feature is owned by Studio" wording hold, or should it say something narrower? | `scripts/remote-run.sh`, `cli/templates/github/workflows/`, `cli/src/remote/`, `cli/src/doctor/checks.ts`, `docs/remote-execution.md`, `docs/github-run-control.md`, `plugin/commands/read-mention.md`, `plugin/hooks/`, `schemas/devscene.config.schema.json`; Studio's `src/`, `research/`; GitHub docs for the primitives |
| `02-harness-standalone.md` | **How the harness behaves on its own, without Studio, under each placement.** The adopter who uses the CLI, the watcher, `/devscene:*` commands and GitHub Actions with no Studio. Under H, S, P and G in turn: what a team of 2, 10 and 50 people can do (who may start runs, how an approval happens, who sees costs and outcomes), what they cannot, and what they must hand-configure. Which GitHub-native primitives already give a team most of it with zero DevScene code (repository roles, teams, CODEOWNERS, environments with required reviewers and their plan limits on private repositories, rulesets, label permissions, Actions `workflow_dispatch` permissions); check their current plan availability (Free, Team, Enterprise) and limits on the web. What the harness's config and docs would need to say so that a Studio-less team is not left with a half-feature. Whether S leaves the standalone harness worse than today. Then the reverse: what would Studio lose if the harness stayed fully generic. End with which placement gives the standalone harness a coherent story. | This repository (as fork 01), `README.md`, `docs/`, `ROADMAP.md`; GitHub docs and pricing pages |
| `03-market-placement-precedents.md` | **Where comparable tools put roles, permissions and approvals, and which side earns.** Without reading forks 01, 02, 04. For each: whether team features live in the open engine or CLI, in a UI / control plane, or in a hosted service; what is free and what is paid; how enforcement works; and what is published about revenue or conversion. Cover developer tools with an engine-plus-UI split (Terraform / HCP Terraform and Sentinel, OpenTofu, Pulumi, Temporal, Dagster, Prefect, Airflow and Astronomer, Argo CD and Akuity, Backstage and Roadie / Spotify's paid plugins, n8n, Grafana, GitLab CE / EE, Gitea / Forgejo, Coder, Renovate / Mend, Docker Desktop), and AI coding agents and their admin controls (Claude Code managed settings and Team / Enterprise roles, GitHub Copilot coding agent policies, Cursor team admin, Devin, OpenHands, Sweep, Factory, others found). Then the demand side: what evidence exists that teams pay for approval flows, RBAC and audit around AI coding agents specifically (vendor tier pages, analyst notes, procurement checklists, "SSO tax" and "enterprise-ready" literature). End with the patterns that recur and which earn. | The web |
| `04-licensing-by-placement.md` | **What licence options each placement allows, and how a paid team feature holds against "clone, strip the key, resell"** (the reason the 2026-11-30 decision closed the governance key; R4.2 asks whether any variant holds). For each placement H, S, P, G: which code would carry the paid value; the licence options for it (Apache-2.0 throughout with a paid closed Studio or module; open core with a separately licensed `ee/` directory as GitLab, n8n, PostHog and Cal.com do; source-available: BSL, FSL / Fair Source, Elastic License 2.0, Sustainable Use License, Polyform; AGPL plus a commercial licence; fully closed Studio); what each licence actually prevents and what it does not (a competitor's resale, a company's internal use without paying, a fork); its enforcement cost for a solo maintainer; its effect on adoption, contributors and acquisition (cite cases: HashiCorp BSL and OpenTofu, Elastic's return to AGPL, Sentry FSL, Redis, n8n). Relicensing mechanics for this repository and Studio today: sole copyright holder or not (`git log` authors, any CLA or DCO), what `NOTICE` and the Apache grant mean for copies already received. Which placement keeps the most licence options open for later. **Lawyer** marks where needed. | The web; `LICENSE`, `NOTICE`, `CONTRIBUTING.md`, `docs/scene-integration-layer-research/04-licensing-delivery-constraints.md`, `11-relicensing-and-past-decisions.md`, `docs/studio-manager-edition-research/04-studio-form-and-licence.md`; Studio's `LICENSE` and `package.json` |

## Rules for every fork file

- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it — `path:line` or `path → ## heading` for a repository, a URL for the web), **Inference** (your own conclusion), **Unverified** (no source checked states it, sources disagree, or only a secondary source says it). Mark every Unverified claim.
- **No claim without a source or an Inference label.** A commercial claim (revenue, conversion, willingness to pay) with no source is not written. "No evidence found" is a valid finding; say what you searched.
- **Repository citations are line-exact** and taken from this branch (Studio: from `/Users/daniel/Work/devscenestudio` as checked out). Do not cite from memory or from an issue's paraphrase when the file is there to read.
- Cite the web by URL, with the retrieval date (2026-12-04) stated once in the method section. Prefer primary docs, pricing pages and source code over blogs. Name pages that failed.
- **Read, do not run.** No test suites, drivers, the watcher or any wrapper. Read-only commands (`grep`, `git log`, `git show`, `gh issue view`, `gh api` GETs) are fine.
- Plain, short sentences; no marketing tone; tables where they compare. About 2,000–4,000 words. Dense beats long.
- This is not legal advice; mark points that need a lawyer as **Lawyer**.

## Fixed opening

```
# Team features research — <fork title>
**Who reads this:** … **It owns:** … **It does not own:** …
## How this was researched   (date, route, sources, the three kinds of statement, searches that found nothing)
```

## Fixed closing

- Forks 01, 02 and 04 end with `## Proposed decision` (text pasteable into an issue: each choice with its reason and citation; say what it means for Studio #28's wording), then `## Open questions` (numbered, each naming who could answer: maintainer, lawyer, a test with teams…), then `## Fork verdict` (3–8 sentences, stating confidence).
- Fork 03 ends with `## What transfers` (the patterns most worth taking, and why), `## Open questions` and `## Fork verdict`.

## After the review

Each fork is reviewed under [`_review_brief.md`](_review_brief.md) into `reviews/<same file name>`. The fork's author then revises the file and appends `## Review response`: one line per finding, saying applied, applied in part (how) or not applied (why).
