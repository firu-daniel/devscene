# Review — 06-suite-as-built.md
verdict: FAIL

Checked: 13 repo claims, 19 web pages (2026-11-29). Repo claims that hold: 23 agent files under `plugin/agents/` (`ls plugin/agents/*.md | wc -l` = 23, plus `README.txt`); `planning_driver.py:267-276` `_graph` raises `ValueError` when `graph.flow != FLOW` (`FLOW` is `:52`, `"task_plan_writing"`); `scripts/run-analytics.sh:1-12`; 96 dirs under `harness-runs/run_analytics/`; `refactor_graphscene_layers/run-analytics.md` → `## Whole run`, `## Planning node sessions`; `graphscene/README.md` → `## What it is` (five static checks, `Executor`, hooks); PTL F3/F5, `### The free / paid line`, `### How option A sits in the repository` (One-way dependency, `:274`); F03 §4.1 Sidekiq 140 copies at $500 (`03-open-core-precedents.md:171`); F03 §1.2 Grafana (`:50`, `:59`); F05 fact 1 quote (`05-free-paid-lines.md:17`); F01 "small to none" (`01-graphscene-comparison.md:149`); Studio `10-recommendation.md` on `dev` (`gh api repos/firu-daniel/devscenestudio/contents/research/product-startup-research/10-recommendation.md?ref=dev`): `:250` is D7 (hosted remote-only), `:420` is Item 18 ("A paid tier inside the same project would lose SignPath eligibility"); `main` holds it under `docs/product-startup-research/`. Web claims that hold: GitHub Enterprise $21, audit log on Free, audit log API Enterprise, environment protection on Enterprise; GitHub docs quote on required reviewers; GitLab Premium $29 billed annually; GitLab approval rules "Tier: Premium, Ultimate"; Linear tiers (admin roles all tiers, private teams/guests/Insights Business, dashboards/audit Enterprise); Langfuse self-host table; Claude Team $20 annual, spend controls on Team, user/org limits, RBAC and audit on Enterprise; Claude Code analytics docs (Team/Enterprise dashboard, Analytics API "not available on the Teams plan"); Cursor Teams "$30+", access controls, granular/group spend and audit on Enterprise, usage analytics on Teams, Bugbot from Premium; Arize AX Pro $50, 30-day retention, SSO/audit Enterprise; n8n €20/€50/€667, Business self-hosted only, insights 7/30/365; OpenHands Teams $500/10 users, self-hosted; Context7 tiers; LangChain Plus $39, 1 LSU = $1, 0.0675 LSU/vCPU-hr, Fleet 7/37 LSUs, "Model costs are included"; OpenAI AgentKit update of 2026-06-03 (Agent Builder gone from 2026-11-30); Vibe Kanban sunsetting notice and 28.9k stars; ccusage MIT, 19.7k stars.

## Must Fix

1. **Onyx misrepresented as having no free self-hosted tier, and used as the precedent for paid connectors.** §2.2 says "Its pricing page names no free self-hosted tier; the GitHub repository it links shows about 20k stars". §2.2(a), L2 and §6.3 rank 5 then rest "third-party connectors" as paid on "Onyx Business". Evidence: https://github.com/onyx-dot-app/onyx states the Community Edition is "available freely under the MIT license", 33.6k stars, 50+ connectors; Onyx docs (https://docs.onyx.app/security/architecture/access_controls) say Community Edition connectors index with public or owner-only access, and document-level RBAC and permission sync are Enterprise / paid. So Onyx's line is **connectors free, permission sync and RBAC paid**: the opposite of the inference drawn. Change: state the MIT Community Edition and its free connectors; recast §2.2(a), L2 and rank 5 as "permission-carrying connectors and per-group access paid, connectors themselves free (Onyx); third-party connectors paid only on Grafana's precedent". Fix the star count or cite the repository for it.

2. **The bridge verdict says B1–B4 have "no precedent for charging".** §3.3 verdict and §6.1 L1 say this. But the file itself cites single-user paid tracing: Arize AX Pro at $50 a month (https://arize.com/pricing/) and LangSmith Plus at $39 a seat (https://www.langchain.com/pricing). Both are hosted. The defensible claim is narrower: there is no **self-run** precedent for charging single-person trace and analytics links, because Langfuse self-host and Phoenix give them free. R3.3 makes hosting a live option, so the hosted precedent is relevant, not void. Change: reword the §3.3 verdict, the L1 cell and the fork verdict to "no self-run precedent; hosted vendors charge for it (Arize AX Pro, LangSmith Plus), see fork 07".

3. **R3.1 is not met for DevScene core.** §2.6 has no "What could go in that would earn" bullet. It is the only package without one, and it is the central product. R3.1: "For every package, also ask what else could go into it that would help it earn." A precedent the file already cites goes unused. OpenHands' self-hosted Teams plan lists "built-in integrations" and "automations" alongside identity and budgets (https://openhands.dev/pricing; PTL F3: "integrations with GitHub, GitLab, Slack, Jira, Azure DevOps and Bitbucket"). Paid integrations with third-party trackers and chat would be a candidate for L2 / §6.3 that the file never weighs. Change: add the bullet to §2.6 and cover:
   - tracker and chat integrations (Jira, Linear, Slack), per OpenHands Teams;
   - extra interactive-test variants (the mobile `qa-tester` variants are declared stubs: `plugin/agents/qa-tester-mobile-mcp.md`);
   - adopter-authored flows and agents.

   Carry the result into §6.3.

## Should Fix

1. **R3.1 fallback to today's DevScene use.** Two places judge the as-built packages by DevScene's current harness use, not by what each package could earn standalone:
   - §2.1(a): "the scale need is unevidenced for DevScene's own users";
   - §2.2(a): connectors are "outside DevScene's harness use, where the corpus is the repository's own files".

   R3.1 asks what would help *each package* earn, and RagScene and GraphScene can sell outside DevScene. Change: judge each against its own standalone market (Onyx/Context7 buyers for RagScene, Sidekiq-style scale buyers for GraphScene). Keep the DevScene-scope remark as a separate note.
2. **Agent builder (R3.2) argued down beyond the evidence.**
   - §5.1 calls DevScene "not an agent builder" because the 23 agents are fixed. But `/devscene:analyze` writes per-project conventions documents those agents load, and `layer-implementer` / `layer-reviewer` take the layer as a dispatch argument. DevScene already builds project-adapted agent context. Weigh "adapts its agents to the project" as a partial yes.
   - §5.3's "the field is crowded" rests on one retirement (OpenAI). The same table shows n8n charging €667 a month for self-hosted Business, a self-run governance price far above OpenHands' $500 per organisation. That is evidence the builder framing could lift the governance price point, and the file does not discuss it.
   - "no edge but review rounds" is unsourced. Label it Inference or cut it.
3. **Studio "what could go in" stops at SignPath.** §2.5 considers no earner compatible with Apache-2.0, for example paid convenience binaries or store listings of the open app, or a paid support channel. Check SignPath Foundation's conditions (https://signpath.org/terms) on selling signed binaries before ruling it out. Mark it Unverified until checked.
4. **Arize Phoenix called "open source".** PTL F3 documents Elastic License 2.0 (https://arize.com/docs/phoenix/self-hosting/license). Arize's own page says "open-source", but ELv2 is not OSI. Say "source-available (ELv2), free to self-run".
5. **Langfuse RBAC "conflict" is resolved already.** §2.3 and Open question 3 call it Unverified, but the page is not contradictory: the plan text says "Enterprise SSO and RBAC" and the table splits org-level RBAC (free) from project-level (Enterprise). PTL F3 documents the same split from the licence-key docs. Mark it Documented and drop OQ3.
6. **n8n Business features.** §5.3 lists SSO, LDAP, environments and Git version control on Business. The n8n page's Business list and its comparison table disagree (the table puts them on Enterprise). Mark Unverified.
7. **Broken internal reference.** §1 row 1 says "§5 grades the split". §5 is agent builders; the split is graded in §6.1–§6.2. Fix it to §6.
8. **R3.6 stop point is thin.** §6.4 says "build the free packages" first. Those are the bulk of the workload and earn nothing either way. Give a stop rule for them too: which packages to stop at, and which to leave unbuilt, if no team asks by a named milestone.
9. **Length: 4,888 words, over the ~4,000 cap.** Cuts, about 900 words:
   - §1 table: keep rows 1–2 and fold rows 3–5 into one sentence;
   - §4 audit cell: keep 3 vendors plus the GitHub exception;
   - §2.5 last Inference bullet and OQ4 (Vibe Kanban's wind-down is unexamined, so it carries no weight);
   - §5.3 Flowise row (Unverified, adds nothing);
   - the §3.2 analytics bullet, which repeats §4's last row;
   - OQ3.

## Nice to Have

1. Claude Team also has Premium seats at $100 a month annually (https://claude.com/pricing). Note it, since Claude Code heavy use sits there.
2. `planning_driver.py:17` is a docstring line. Cite `:52` (`FLOW`) with `:267-276` instead.
3. Context7 Enterprise is self-serve per seat for up to 50 members (https://context7.com/plans), not only custom-priced.
4. The GitHub pricing page lists "Required reviewers" on Team, meaning pull-request reviews. The §4 approvals cell rightly cites the docs page for environments. Say "environment required reviewers" to avoid the clash.
