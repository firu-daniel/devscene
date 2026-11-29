# Scene integration layer research — the suite as built

**Who reads this:** the maintainer re-deciding where, or whether, a free / paid line sits once the whole Scene suite exists (#497, round 3), and the writer of the rewritten synthesis. **It owns:** each package as if built, against its closest comparable products and their public prices; what more could go into each package to help it earn; the cross-package experiences only the bridge gives; the team features one by one; DevScene and the flow host as agent builders; the free / paid line re-derived under rulings R3.1–R3.4. **It does not own:** hosting depth (fork 07), licence and relicensing mechanics (fork 11), services (fork 08), acquisition (fork 09), market demand (fork 10), prices for the suite, or a decision.

## How this was researched

- **Date and route.** 2026-11-29, round 3, on `chore_scene_integration_layer_research` (from `dev` at `39db386a`); every web page retrieved that day. Sources: `_brief.md` (R3.1–R3.6 win over the earlier framing); #497; the round 2 synthesis and forks 01–05 (**F01**–**F05**); `docs/paid-team-layer-research.md` (**PTL**); `docs/rag-extraction-research/README.md`; `harness-runs/run_analytics/`; `graphscene/`, `devscene-flow-host/`, `plugin/`; the Studio repository via `gh` (issue #1; `research/product-startup-research/10-recommendation.md` on `dev`).
- **Web.** Vendors' own pricing pages, docs and repositories, linked where cited. Where a fetched pricing table lost its tier markers, the vendor's docs page was read instead, or the gap is stated.
- **Three kinds of statement**, as in PTL → `## How this was researched`: **Documented** (a source states it: URL, or `path:line` / `path → ## heading`), **Inference** (this fork's conclusion), **Unverified** (secondary only, or sources disagree). A fork's own label carries over when cited.
- **Assumption (R3.1).** Every package exists and works, and `devscene-flow-host` or a successor is the bridge linking them into DevScene. "Today" means the repository at `39db386a`. Each package is judged on what it could earn in its own market; its use inside DevScene is noted separately.
- **No new commercial claim for the suite.** Every price is a comparable vendor's, from its own page. No source gives a paying share for any of them.

---

## 1. What the round 3 assumption changes in forks 01–05

| Earlier verdict | Its ground | Under R3.1 |
|---|---|---|
| Closed integration layer, flow host as bridge: **ruled out as framed** (F05 §3.2; synthesis §4.3) | Fact 1: "Nothing in the flow host is an integration" (F02 §4) | **Fact 1 falls by assumption**: the bridge now holds the links. Facts 2–4 still hold: the host is the free run engine (F02 §3); its code on `dev` stays Apache-2.0 (F04 §1); enforcement against a renamed copy is weak (F04 §2.2). The verdict moves from "ruled out" to "possible only as a split": a free run host plus a separate bridge package of new code (Inference). §6 grades the split. |
| Option 3, basic integration free and deeper paid: collapses into option 1 (F05 §3.3) | The deeper links had no code | The links now have content (§3). The cross-repository part still coincides with the team layer; the single-repository part is no longer empty (Inference). |

The other round 2 verdicts stand: GraphScene's standalone audience "probably small to none" (F01 §7), since R3.1 assumes a working package, not users; the paid Postgres store ruled out (F05 §3.8); the Grafana precedent (F03 §1.2), now bearing on the bridge (§3.2).

---

## 2. Each package, as built

### 2.1 GraphScene

- **What it is.** A declarative, schema-checked flow-graph walker with review rounds, executor-return checks, step mode for non-Python hosts, and a run loop with hooks (`graphscene/README.md` → `## What it is`). As built, F01's adopt rows have landed: SQLite store with history, event callback, Windows locking, Mermaid renderer, function-node executor (F01 §5).
- **Comparable products.** LangGraph is MIT (PTL F1); LangChain earns from LangSmith beside it: Plus at "$39 / seat per month", Agent Server deployment at "0.0675 LSU/vCPU-hr" runtime compute, "1 LSU = $1.00" ([LangChain pricing](https://www.langchain.com/pricing)). CrewAI is free for "50 workflow executions/month"; RBAC, SSO and self-hosting are Enterprise ([CrewAI pricing](https://www.crewai.com/pricing)).
- **What earns for comparables.** Hosted deployment, or enterprise controls on self-run deployments. None found sells the graph library itself (Documented for LangGraph, PTL F1; Inference for the field).
- **What could go in that would earn, in its own market.** (a) Scale features the customer runs, the Sidekiq pattern: multi-worker execution, a highly available Postgres store, a durable queue. Sidekiq Pro sold about 140 copies at $500 in 2012–13 (Documented, F03 §4.1). (b) A visual debugger and replay (F01 §5). **Inference:** (a) is the one library-level paid shape with a self-run precedent, for teams running many agent walks at once. Sidekiq sold scale to an existing user base, and GraphScene has none yet (F01 §7), so (a) earns only after a free audience exists.
- **DevScene scope (note).** DevScene runs one walk per branch, so its own users would not need (a) (Inference).

### 2.2 RagScene

- **What it is.** Docs retrieval for agents: CLI, stdio MCP, `serve --http`, embedded or customer-run Postgres store, model-free BM25 by default, opt-in hybrid and rerank (`docs/rag-extraction-research/README.md` → `## 1.`, `## 3.`).
- **Comparable products.**
  - **Onyx.** The Community Edition is "available freely under the MIT license", indexing "50+ applications", with 33.6k stars; Enterprise adds SSO with SCIM, RBAC, usage analytics, query history for auditing and whitelabeling ([repository](https://github.com/onyx-dot-app/onyx)). In Community Edition, connector documents are either "public to every user" or visible only to the credential owner. Group-level access and syncing permissions from the source system need the "Business or Enterprise plan" ([access controls](https://docs.onyx.app/security/architecture/access_controls)). Business is "$20 per user per month" annually ([pricing](https://onyx.app/pricing)).
  - **Context7.** Free with 1,000 calls, public repositories only; Pro at "$10 per seat/month" adds "Private repositories and team collaboration"; Enterprise is self-serve per seat up to 50 members, with SSO and self-hosting ([plans](https://context7.com/plans)).
- **What earns for comparables.** Onyx gives connectors away and charges for **permissions carried into the index**: per-group access and permission sync. Context7 charges for private sources and team sharing.
- **What could go in that would earn, in its own market.** (a) Permission-carrying connectors: source ACLs synced into the index, per-group access, usage dashboards (Onyx's paid line). (b) Private sources and team sharing (Context7 Pro). (c) Scale at 10⁶ chunks, the RAG research's open latency risk (same file → `## 1.`). Plain connectors are free at Onyx; paid third-party connectors rest on Grafana alone (F03 §1.2). **Inference:** (a) is RagScene's strongest standalone earner, against an MIT rival that already has the connectors.
- **DevScene scope (note).** DevScene's corpus is the repository's own files, so (a) adds nothing there (Inference).

### 2.3 TraceScene

- **What it is (as built).** A trace store and viewer over runs: GraphScene passages, node sessions, sub-agent calls, gate rounds, refusals. Today a name only (F02 §4).
- **Comparable products.**
  - **Langfuse self-hosted Open Source:** "Self-host all core Langfuse features for free without any limitations", evals and prompt management included. Organisation-level RBAC is free, while project-level RBAC, audit logs, "Data retention management", the SCIM API and UI customisation are Enterprise ([self-host pricing](https://langfuse.com/pricing-self-host); PTL F3 documents the same split).
  - **Arize Phoenix** is source-available under Elastic License 2.0: "Self-hosting on your own infrastructure or in your cloud account is free and fully permitted", with "no feature gates" ([licence](https://arize.com/docs/phoenix/self-hosting/license)). Hosted Arize AX Pro is $50 a month with 30-day retention; SSO and audit logs are Enterprise ([pricing](https://arize.com/pricing/)).
  - **LangSmith Plus,** $39 a seat, hosted; self-hosting only on Enterprise ([LangChain pricing](https://www.langchain.com/pricing)).
- **What earns for comparables.** Self-run: retention, audit, project roles, SCIM. Hosted: tracing itself, even for one user.
- **What could go in that would earn.** The Langfuse EE line, export connectors to Datadog or Splunk (Grafana's pattern), or a hosted tier (fork 07). **Inference:** a self-run TraceScene charging for tracing would sit below Langfuse's and Phoenix's free offers.

### 2.4 Run analytics

- **What it is.** Per-branch records of every headless session and gate round: cost, tokens, cache use, latency percentiles, permission denials, slowest sub-agent, per-planning-node cost, network refusals (`scripts/run-analytics.sh:1-12`; `harness-runs/run_analytics/refactor_graphscene_layers/run-analytics.md` → `## Whole run`, `## Planning node sessions`). 96 branch records sit under `harness-runs/run_analytics/`. It shipped in 0.7.x under Apache-2.0 (`_brief.md` → `## Framing`).
- **Comparable products.** ccusage: MIT, 19.7k stars, reporting daily, session and 5-hour-block cost "from local data" ([repository](https://github.com/ryoppippi/ccusage)). Anthropic: Claude for Teams and Enterprise get a dashboard of "lines of code accepted, suggestion accept rate, daily active users and sessions", PR contribution metrics, a leaderboard and CSV export. The Enterprise Analytics API "is not available on the Teams plan" ([analytics docs](https://code.claude.com/docs/en/analytics)). Team seats are $20 a month annually, Premium seats $100, with "5x the usage" ([Claude pricing](https://claude.com/pricing)).
- **Free capability against them.** Finer on one axis: cost and time per node, review round and gate round, which neither source describes (Inference).
- **What could go in that would earn.** Rollups across repositories and members, the team-layer item (PTL → `### The free / paid line`). **Inference:** teams on Claude plans already get per-member analytics, so a paid version must sell cost per phase, reviewer and finding, and success rate per branch.

### 2.5 DevScene Studio

- **What it is (as built).** An Electron board over harness runs: GitHub-Issue To Do column, In Progress and Done, run detail with analytics, and pause, answer and resume through CLI verbs. It is Apache-2.0 for SignPath signing and runs no Claude session (Studio issue #1 → `## Decisions taken`).
- **Comparable products.** Vibe Kanban, an open-source board for coding agents in worktrees: "Vibe Kanban is sunsetting. The project will continue as open source and community maintained"; about 28.9k stars ([vibekanban.com](https://www.vibekanban.com/)). Conductor, for parallel Claude Code agents on a Mac: free, with a $50-a-month Pro tier per secondary sources (**Unverified**).
- **What could go in that would earn.**
  - **Paid code in the app** is ruled out while it signs through SignPath. The Foundation requires "an OSI-approved Open Source license without commercial dual-licensing for all components" and no "proprietary, non open-source component" ([SignPath terms](https://signpath.org/terms)).
  - **Selling the open app's signed binaries, or paid support:** the terms do not address either (same page), so whether they are compatible is **Unverified**. Ask SignPath.
  - **The display surface for team features** through CLI verbs (`_brief.md` → `## Framing`).
  - **A hosted remote-only Studio**, D7 in Studio's `10-recommendation.md:250`, which belongs to fork 07.

### 2.6 DevScene core

- **What it is.** The unattended delivery harness: reviewed plans, per-layer units, a reviewer chain, gates, user-review rounds, remote runs on the adopter's Actions (`README.md`; PTL F3).
- **Comparable products.** OpenHands Teams, self-hosted, at $500 a month with 10 users and $50 per extra seat, lists "Built-in integrations", "Automations", "Multi-user identity & RBAC", "Budgeting controls" and SSO/SAML ([OpenHands pricing](https://openhands.dev/pricing)); its integrations reach GitHub, GitLab, Slack, Jira, Azure DevOps and Bitbucket (PTL F3). Cursor includes Bugbot and cloud agents from Teams at "$30+/user/month" ([Cursor pricing](https://cursor.com/pricing)).
- **What could go in that would earn.**
  - (a) **Tracker and chat integrations:** start runs from Jira or Linear issues, report and answer parked runs in Slack. OpenHands sells "Built-in integrations" and "Automations" on its self-hosted Teams plan (above). Today DevScene reaches only GitHub; `forge: gitlab` "writes nothing in this release" (`schemas/devscene.config.schema.json:48`).
  - (b) **More interactive-test variants.** The mobile `qa-tester` variants are declared but "NOT implemented in this release" (`plugin/agents/qa-tester-mobile-mcp.md`). No comparable above sells one separately, so it earns, if at all, inside a tier.
  - (c) **Adopter-authored flows and agents** (§5): the builder route.
  
  **Inference:** (a) has the clearest self-run precedent, and reaches systems a team already pays for (Grafana's pattern, F03 §1.2).

---

## 3. The bridge

### 3.1 What only the bridge gives

"Scope" is whether one person needs it or only a group (PTL's rule).

| # | Experience | Packages linked | Scope |
|---|---|---|---|
| B1 | A trace per plan unit: from a review finding to its unit, sessions, gate round and fixing commit | TraceScene, GraphScene passages, run records | One person |
| B2 | Retrieval over the run corpus: past findings, refused fixes, lessons, earlier plans | RagScene, run artifacts | One person |
| B3 | Cost and quality by phase: cost per round, findings per reviewer, retries per node | Run analytics, TraceScene, GraphScene | One person |
| B4 | One pane: Studio's run card opens the trace, analytics and retrieval that run used | Studio, all three | One person |
| B5 | The same across repositories and members, with a shared lessons index | All, across repositories | Group |
| B6 | Policy in the graph: approval or budget gates inserted by organisation policy, written to audit | GraphScene, team features, run records | Group |

**Inference.** B1–B4 serve one maintainer on one repository. B5 and B6 exist only for a group, and they are §4's team features seen from the bridge.

### 3.2 Do comparable suites charge for such links?

- **Traces linked to the work.** Anthropic links Claude Code sessions to merged PRs in contribution metrics included with Team and Enterprise seats ([analytics docs](https://code.claude.com/docs/en/analytics)). Self-run, Langfuse and Phoenix give tracing free (§2.3). Hosted, Arize AX Pro ($50 a month) and LangSmith Plus ($39 a seat) charge for it even for one user (§2.3). **Inference:** no self-run product read charges single-person trace links separately; hosted vendors charge for them as part of the hosted product.
- **Links inside a vendor's own stack.** Grafana ships links to Loki, Tempo and Prometheus as core data sources and charges for Splunk, Datadog and ServiceNow. No vendor was found closing the links between its own open packages, and Langfuse opened its product features in 2025 (Documented, F03 §1.2).

### 3.3 Would teams pay for the bridge?

- **For, B5 and B6.** Group-scope analytics and policy are gated behind paid tiers almost everywhere (§4).
- **Against, B1–B4.** Self-run comparables give them free, and Grafana's precedent runs against closing them. They read open wires (MCP, JSONL, files under `<stateDir>`, F02 §4), so a fork could write them. Hosted vendors do charge single users for traces (§3.2), which is fork 07's question (Inference).
- **Against, the whole bridge.** Claude Team and Enterprise already supply member usage, contribution metrics and spend controls (§2.4, §4), so the bridge must sell phase-, reviewer- and finding-level attribution (Inference). Demand: none found here (fork 10).

**Verdict on the bridge (Inference).** Group-scope links (B5, B6) are plausibly sellable on the gating evidence. Single-person links (B1–B4) have no self-run precedent for charging and one against it; hosted vendors charge for their equivalent (fork 07).

---

## 4. The team features, one by one

"Who needs it" is Inference; every gating cell cites the vendor.

| Feature | Who needs it | How comparable tools gate it |
|---|---|---|
| **Roles** per repository | The lead, once a second person starts runs | Basic often free: Linear admin roles in every tier ([Linear](https://linear.app/pricing)); Langfuse organisation RBAC ([Langfuse](https://langfuse.com/pricing-self-host)). Finer roles paid: Langfuse project RBAC, n8n custom roles ([n8n](https://n8n.io/pricing/)), Claude role-based access ([Claude](https://claude.com/pricing)), all Enterprise |
| **Permissions**: who may start runs, where, with which models and MCP servers | Security or platform owner; today one allow-list, `DEVSCENE_RUN_ACTORS` (PTL F5) | Paid: Cursor Enterprise "Repository, model, and MCP access controls" ([Cursor](https://cursor.com/pricing)); Linear private teams on Business ([Linear](https://linear.app/pricing)); Onyx per-group access ([Onyx docs](https://docs.onyx.app/security/architecture/access_controls)) |
| **Approvals** before a member's run starts or merges | Repository owners; regulated teams | Paid: GitHub environment required reviewers "only available for public repositories" below Enterprise ([GitHub docs](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)), Enterprise $21 a user ([GitHub pricing](https://github.com/pricing)); GitLab approval rules "Tier: Premium, Ultimate" ([docs](https://docs.gitlab.com/user/project/merge_requests/approvals/rules/)), Premium $29 ([pricing](https://about.gitlab.com/pricing/)) |
| **Budgets** per member and repository | Whoever pays the API bill | Paid: Claude Team "Spend controls", user and org limits on Enterprise ([Claude](https://claude.com/pricing)); Cursor Enterprise only ([Cursor](https://cursor.com/pricing)); OpenHands Teams ([OpenHands](https://openhands.dev/pricing)) |
| **Audit** of starts, approvals, pauses, answers | Compliance, security, incident response | Top tier: Linear, Langfuse, Cursor Enterprise (pages above). Exception: GitHub's "Audit log" is on Free, its API on Enterprise ([GitHub pricing](https://github.com/pricing)) |
| **Analytics** across branches, repositories, members | Engineering managers | Mid tier: GitLab Value Streams Dashboard "Tier: Premium, Ultimate" ([docs](https://docs.gitlab.com/user/analytics/value_streams_dashboard/)); Linear Insights on Business ([Linear](https://linear.app/pricing)); Cursor usage analytics on Teams. Anthropic bundles Claude Code analytics with Team seats ([docs](https://code.claude.com/docs/en/analytics)) |

**Inference.** Audit, approvals, budgets and fine-grained permissions are the most consistently gated, usually at the top tier, and only a group needs them: this supports PTL's line. Basic roles are often free. Cross-member analytics is mid-tier and Anthropic bundles a version with its seats. Almost every vendor above is hosted or large, OpenHands' self-run Teams excepted, so the gating shows what customers accept paying for, not that a solo maintainer's module would sell.

---

## 5. DevScene and the flow host as agent builders

### 5.1 Is either one today?

- **DevScene adapts its agents to each project, but the process is fixed: a partial yes** (Inference from the repository).
  - **For:** `/devscene:analyze` writes the adopter's conventions documents and project file from their own code (`plugin/commands/analyze.md`, description). `layer-implementer` takes "the layer [...] as a dispatch argument, together with that layer's path scope and the conventions document that supplies its rules" (`plugin/agents/layer-implementer.md:3`). The layers come from the adopter's `devscene.config.json` (`schemas/devscene.config.schema.json:149`), and phases are toggles (`:217`). So DevScene already builds project-specific agent context.
  - **Against:** the adopter does not author agents or flows. The 23 agent definitions are the plugin's (`plugin/agents/`). The planning driver refuses any graph whose flow is not `FLOW`, `"task_plan_writing"` (`devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py:52`, `:267-276`). Node prompts, hooks and records are DevScene's (F02 §2).
- **GraphScene is the builder-shaped part:** a declarative graph file, a schema, five static checks, review rounds, an `Executor` protocol and hooks (`graphscene/README.md` → `## What it is`). It has no editor or viewer (PTL F5).

### 5.2 Could it become one?

**Inference.** As built, the pieces are there: GraphScene graphs, a Claude Code CLI executor, Studio drawing and editing graphs, TraceScene showing each walk, and `/devscene:analyze` adapting agents to the project. Together they make a builder of review-gated agent pipelines, fitted to the adopter's code, that run as CLI sessions on the adopter's machines. What it lacks is a general host. Today's binds prompts, hooks and records to DevScene's flows, so a builder host is new code.

### 5.3 How it compares, and what builders charge

| Product | Shape | How it earns |
|---|---|---|
| LangSmith Fleet | Hosted | LSUs per organisation (7 free, 37 on Plus); "Model costs are included" ([LangChain](https://www.langchain.com/pricing)) |
| OpenAI Agent Builder | Hosted, visual | "Included with standard API model pricing"; "From November 30, 2026 onward, they will no longer be available" (update of 2026-06-03, [OpenAI](https://openai.com/blog/introducing-agentkit)) |
| n8n | Self-hostable | Cloud €20 and €50 a month; Business €667 a month, self-hosted only; audit and log streaming on Enterprise ([n8n](https://n8n.io/pricing/)); Business's SSO, environments and Git control appear on its card but not its table (**Unverified**) |
| Dify | Self-hostable | Cloud $590 and $1,590 per workspace a year; Community self-hosted free; Enterprise with SSO ([Dify](https://dify.ai/pricing)) |
| CrewAI | Framework plus platform | 50 free executions a month; Enterprise with RBAC, SSO, own infrastructure ([CrewAI](https://www.crewai.com/pricing)) |

**What this changes commercially (Inference).**
- **Two routes.** Builders earn by hosted execution (LangSmith, n8n Cloud, Dify Cloud) or by self-hosted governance (n8n Business, CrewAI and Dify Enterprise). The self-run route is §4's governance line again.
- **It may lift that line's price point.** n8n's self-hosted Business is €667 a month, above OpenHands' $500 per organisation (§2.6): one data point each, and n8n has an installed base this suite lacks.
- **"Model costs are included" is closed to DevScene** (PTL F2).
- **It costs focus.** One builder is being retired (OpenAI's). A general builder would move DevScene from its fixed reviewed process (PTL F3) into a category where its differentiators would be review rounds and project-adapted agents.
- **So it adds no new self-run paid line**, but could widen GraphScene's free audience and raise what the governance line charges. Hosted execution is fork 07's.

---

## 6. The free / paid line, re-derived

Relicensing is allowed (R3.4; mechanics in fork 11), and hosting is weighed, not vetoed (R3.3; depth in fork 07).

### 6.1 Candidate lines

| Line | Paid | Fits the evidence? |
|---|---|---|
| L1. Bridge closed whole | B1–B6 | **Weak self-run.** It charges single-person links that self-run comparables give free; Grafana and Langfuse run against it (§3.2); a fork can write B1–B4 on open wires; Apache code on `dev` stays free (F04 §1). Hosted vendors do charge for single-person traces (fork 07) |
| L2. Group scope paid: PTL's line, widened | §4's features, B5, B6, retention, permission-carrying RagScene connectors, tracker and chat integrations | **Best fit to the gating evidence** (§4; Onyx §2.2; OpenHands §2.6). Meets "free is everything one person needs" (PTL → `### The free / paid line`) |
| L3. Scale paid | Multi-worker GraphScene, HA store, large-corpus RagScene | One precedent, Sidekiq (F03 §4.1); it needs a free user base first (§2.1) |
| L4. Licence requiring team payment | Team use of new versions | Future versions only (F04 §1); fork 11 |
| L5. Hosted | Hosted traces, analytics, runs, Studio control plane | Hosted vendors charge even single users (§3.2); fork 07 |
| L6. No paid line | Nothing | Acceptable: no demand evidence for any line (§3.3) |

### 6.2 The re-derived line

**Inference.** Under R3.1 the line falls where PTL drew it, widened:
- **Free:** every package at full single-person capability, connectors without permission sync included, and the bridge's single-repository links (B1–B4).
- **Paid:** what only a group needs: audit, approvals, budgets, fine-grained permissions, cross-repository and cross-member analytics (B5), policy in the graph (B6), retention, permission-carrying connectors, and tracker and chat integrations.
- **Changed from round 2:** the closed bridge is no longer ruled out on fact 1. Only its group-scope part survives, and that part coincides with the team layer. The bridge is the *delivery vehicle* for the team layer, not a separate paid line.
- **Layout this implies:** a free run host (today's flow host) and a separate bridge package. Its single-repository links are free. Its group parts sit behind whatever licence and key fork 11 recommends, keeping the one-way dependency (PTL → `### How option A sits in the repository`).

### 6.3 The strongest paid candidates, ranked by gating evidence

| Rank | Candidate | Evidence it is charged for | Weakness |
|---|---|---|---|
| 1 | **Audit** of run starts, approvals, pauses, answers | Top tier at Linear, Langfuse, Claude, Cursor, Arize, n8n; Premium at GitLab (§2.3, §4, §5.3) | GitHub's basic audit log is free; DevScene's records are committed files a fork can read |
| 2 | **Approvals** before a member's run | GitHub Enterprise for private repositories; GitLab Premium (§4) | Teams on GitHub Enterprise already have environment approvals |
| 3 | **Budgets** per member and repository | Claude, Cursor Enterprise, OpenHands Teams (§4) | Anthropic's spend limits cover part of it for Claude plan users |
| 4 | **Tracker and chat integrations** (Jira, Linear, Slack) | OpenHands Teams "Built-in integrations", "Automations" (§2.6) | Not built; no adopter survey of which systems teams use (F03 OQ3) |
| 5 | **Run-level analytics across repositories and members** (B5) | Mid tier at GitLab, Linear, Cursor (§4) | Anthropic bundles member analytics with seats (§2.4) |
| 6 | **Permission-carrying RagScene connectors** | Onyx Business or Enterprise (§2.2) | Onyx's MIT edition already has the connectors; standalone market, outside DevScene's harness use |

### 6.4 Where to stop (R3.6)

**Inference.** Every candidate in §6.3 is new code over open formats, protected only by being first and better (F05 §3.1). The free packages are most of the workload and earn nothing either way, so the stop rule covers them too:
- **Keep building** what DevScene's own runs use and gain from: GraphScene's adopt rows, the flow host's next drivers, run analytics as it is, retrieval as it ships. These pay off whether or not anyone pays (synthesis §2).
- **Leave unbuilt until a team asks** the packages and features that only serve a market not yet seen: GraphScene's scale features, RagScene extraction beyond today's retrieval, connectors, TraceScene beyond a local B1 view, Studio beyond v1, a general builder host, and every §6.3 paid feature.
- **Name the milestone.** The maintainer sets one checkpoint: the demand probe (synthesis §8 step 5), or a fixed date after the first npm release carrying the flow host. If no team has asked to pay by then, drop the second list and treat the suite as free (L6) or as a base for services (fork 08).
- **The first paid feature, if a team asks:** audit or approvals, the most consistently gated.

---

## Open questions

1. **Which bridge experiences a team would pay for**, and whether Anthropic's own Team and Enterprise tooling leaves room. B5 and B6 rest on large vendors' gating, not on any DevScene team. A real offer settles it (synthesis §8 step 5; fork 10).
2. **SignPath and selling the open app** (§2.5). Ask SignPath.
3. **n8n Business features** (§5.3). Ask n8n.
4. **One bridge package or two.** The maintainer decides, with fork 11's licence answer.
5. **The agent-builder route and GraphScene scale features.** Worth building only if an adopter outside DevScene shows up (F01 OQ4). The maintainer decides.

## Fork verdict

Judged as built, the bridge has real content, which removes round 2's ground for ruling the closed bridge out. The comparables split it in two. What one person needs (B1–B4) is free in every self-run product checked, and no vendor closes links inside its own open stack; hosted vendors do charge single users for traces (fork 07). What only a group needs is gated almost everywhere: audit, approvals, budgets, fine-grained permissions, cross-repository and cross-member analytics, policy in the graph. Tracker and chat integrations (OpenHands Teams) and permission-carrying connectors (Onyx, which gives the connectors away) join it on direct precedent. So the line is PTL's group line, widened, with the bridge as its delivery vehicle. DevScene is partly an agent builder already; a full one adds no new self-run line but might raise the governance price. Confidence: moderate on where comparables draw the line, low on whether any team would pay DevScene, since no demand was measured and Anthropic's team plans cover part of the ground. "No paid line holds" stays open; §6.4 says where to stop.

## Review response

Review: `reviews/06-suite-as-built.md`. Every claim was checked on 2026-11-29 first; every finding is **applied**.
- **MF1:** Onyx's MIT edition and free connectors confirmed. Permission sync and groups are "Business or Enterprise". §2.2, §4, L2 and rank 6 recast.
- **MF2:** now "no self-run precedent; hosted vendors charge" (§3.2, §3.3, L1, verdict).
- **MF3:** OpenHands Teams' "Built-in integrations" and "Automations" confirmed. §2.6 earners added; §6.3 rank 4.
- **SF1:** packages are judged in their own market, with DevScene scope noted separately.
- **SF2:** §5.1 is a partial yes; n8n's €667 is set against OpenHands' $500.
- **SF3:** SignPath terms checked; selling binaries or support is Unverified.
- **SF4:** Phoenix is ELv2.
- **SF5:** the Langfuse split is Documented.
- **SF6:** n8n Business is Unverified.
- **SF7:** the cross-reference points to §6.
- **SF8:** §6.4 has a stop rule.
- **SF9:** the listed cuts are made, plus more. Additions keep the file near 4,500 words.
- **NtH1–4:** applied.
