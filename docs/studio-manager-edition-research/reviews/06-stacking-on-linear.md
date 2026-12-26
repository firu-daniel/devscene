# Review — 06-stacking-on-linear.md
verdict: FAIL

Checked: 12 repository claims and 24 web claims, 2026-12-03.

Repository claims that held:
- The "no Linear integration" finding. `grep -rniw linear` over `scripts/`, `cli/src/`, `cli/templates/` and `plugin/` returns nothing, and Studio's `src/` and `README.md` have no hit.
- `task-plan-writer.md:111`: the 20 / 10 / 5 bands and the uncapped `story_points_total`.
- `statistics-plan-writer.md:70-94`: the denominator.
- `harness-run-lib.sh:3921-3930`: the branch fold.
- `github-issue-trigger.md`: `## 1.`, `## 3.`, `## 4.` and `## 6.` (Jira's Send web request, GitLab's relay).
- `watcher.md → ## 1.`, `remote-execution.md → ## 5.` and `## 9.`, and `github-run-control.md → ## 4.` and `## 5.`.
- `03 → §2`: 14,457 points over 98 branches, so ≈147.5 per branch.

Web claims that held:
- Larridin's listing: `@larridin`, read-only access, cost per issue, completion rates, "per-team and per-developer signals", no price.
- `agents-in-linear`: agents are not billable, and Insights can be sliced by Delegate.
- `agent-interaction`: the 5 s and 10 s rules, the activity types, and plans as a technology preview. `developers/agents` documents only webhook delivery.
- Everhour: $8.50 per seat billed yearly, minimum 5 seats, Linear on paid plans only.
- Cyrus: $50 / $120 / custom / free Community.
- Swarmia: admin auth and webhooks, cycles shown as sprints.
- Jellyfish: 2025-11-12, webhooks, COO quoted.
- DX: a service account's API key.
- Span: its five entities.
- Insights: Business and Enterprise, measures, "Issue count by Assignee", CSV.
- Dashboards: 2025-07-24.
- Insights in public beta on Plus, 2023-03-23.
- Coding sessions: 2026-06-11.
- Bring-your-own-key: 2026-11-12.
- Copilot GA: 2026-07-23.
- Merlin's "at least one teammate".
- Cyrus Community's tunnel.

## Must Fix

1. **The case against a view inside Linear (form ii, the new option F) rests on an overstated EU argument, and the verdict leans on it.** The verdict says Linear "argues against a view inside Linear, where the EU policy lock cannot hold". §4.2 row ii gives the reasons, and three of them are wrong or overstated:
   - "Anything written into Linear is … sliceable by Assignee in Insights" is true of issue **fields and labels**. It is not true of an agent's reply or comment, which is the form Larridin uses. Insights measures issue count, Effort, cycle, lead, triage time and issue age (`linear.app/docs/insights.md`, fetched), not comment text. An `@devscene` reply carrying only team-level aggregates above *k* would be written by the app, which could apply the policy file itself.
   - "A model-written answer would hit rule 12" misreads rule 12. The rule is "No model-generated evaluation of **people**" (`README.md → §3`). A templated or model-phrased team-level summary is not that.
   - The real weaknesses of F go unweighed:
     - A maintainer-hosted agent app puts Linear and run data through the vendor's server, against rule 5 ("No vendor data path"), unless each adopter hosts it.
     - It needs the always-on endpoint (§4.4).
     - Fork 05 found that Linear's terms bar products "competitive to the Service" (§2.2(g)) and that Linear may withdraw API access at will (§2.3) (`05 → §5`). That bites hardest on an analytics app living inside Linear beside Insights and Dashboards.

   Fix: restate row ii and the verdict. Separate field and label write-back, which Insights can slice by person (keep the warning in §3.3), from app replies, which DevScene could keep team-level. Drop or correct the rule 12 claim. Weigh F on hosting, rule 5 and the 05 terms risk, and note that F is the only market-tested Linear-native shape (Larridin). The conclusion may still be "A first", but it must rest on these reasons.

## Should Fix

1. **"The differentiator is weaker" needs caveats it lacks.** Three facts narrow §5's "weaker in one half":
   - **Estimates are opt-in per team.** They are turned on in Team Settings → General → Estimates. When a team has not enabled them, Linear computes statistics at "a default value of 1 estimate point per issue" (`linear.app/docs/estimates.md`, search excerpt; the page 404s on fetch, as the file says). Only teams that estimate get a human sizing before the work.
   - **The Delegate slice is documented on one page only.** `agents-in-linear` says Insights can be sliced by Delegate; the Insights page itself does not mention Delegate. Fork 05 flags this difference (`05 → §4.4`) and leaves it as `05` OQ4. This file states "sliceable by Delegate" as plain fact (§3.4, §4.1, §5).
   - **Linear sets no estimate against an outcome.** `05 → §3` notes that "estimates are inputs to Effort, never set against outcomes". A per-issue number is not a plan: there is no task breakdown, review cost or rate.

   Fix: state that the half is weaker **only for Linear teams that estimate**, mark the Delegate slice as untested, and soften §5 and the verdict to match.
2. **Form i (option A plus a Linear read) leaves two gaps.**
   - (a) **No join key.** Joining runs to Linear teams needs a Linear issue ID in the run's records. Nothing carries one today: the trigger takes a GitHub issue or a dispatch, and the PR body says only `Started from #<n>.` So the gain "the team key the records lack" depends on a free-core change: a Linear ID in the task prompt's provenance or in the per-branch JSON record of `03 → §4`, or the PR-title change of §3.3. Say so, and tie it to the free-core record `README.md → §8` already puts first.
   - (b) **Terms risk.** The option-A conclusion ignores the terms risk fork 05 found (§2.2(g), §2.3). Open question 5 sends this to "fork 05", but fork 05 has already answered it: a **Lawyer** point and a platform risk, not a bar. Cite `05 → §5` and close OQ5, or narrow it to what 05 left open.
3. **Screenful's prices are wrong, and the page was reachable.** `screenful.com/pricing` (fetched 2026-12-03) lists:
   - Starter $29, Pro $59, Scale $129 and Enterprise $399 a month.
   - Two months free when paid annually.
   - Unlimited users on every plan.
   - Plans priced by **data sources**, "a team in Linear" counting as one. Starter has 6 sources and Pro 15.

   The file's "Pro $72/month (unlimited users, 6 data sources)" is wrong, and Capterra's $39 / $79 / $149 / $399 is also stale. Replace the figures and mark them Documented. That strengthens §4.3's "per Linear team imported" precedent. Name the unit precisely: data sources, of which a Linear team is one.
4. **Route 3.2 a: label sync is documented.** `linear.app/docs/github` (fetched) lists "labels" among the properties synced by GitHub Issues sync. Two-way sync is limited to "one repo … at a time". Actions map to a user who has connected a personal GitHub account; otherwise the actor is not stated. Update the row and narrow open question 1 to the remaining point: which GitHub actor applies the label when no personal account is connected.
   - On PR linking (§3.3): the same page documents the ID in the branch name, the PR title, a commit message, or the description with a magic word (`Fixes ENG-123`). It gives only hyphenated examples, so open question 3 stands.
5. **A claim labelled Documented is an inference.** "Runners that execute Claude Code on the team's own machines (Merlin, Comma, Kadmo, Cyrus) still put a vendor-hosted app or a tunnel in front" sits under "(Documented from the directory and vendor docs)". Only Cyrus documents this: its self-hosting guide offers a Cloudflare Tunnel, ngrok or a VPS, and Hookdeck publishes a Cyrus relay guide. Merlin's listing says nothing about how it receives webhooks (fetched), and fork 05 marks the same point Unverified or Inference (`05 → §4.3`, `05` OQ7, which is addressed to this fork). Label the Merlin, Comma and Kadmo part as Inference or Unverified, and answer `05` OQ7 as far as the evidence goes.
6. **"The only Linear mentions outside this folder" is inaccurate, and one of the missed mentions matters.** Linear also appears in:
   - `docs/scene-integration-layer-research/README.md:111,114,115`;
   - `03-open-core-precedents.md:224` ("Third-party connectors as a paid line");
   - `12-revenue-odds.md:52`, revenue route **R5 "Paid connectors (Jira, Linear, Slack) sold alone"**.

   The no-integration conclusion holds. But SIL already rated a paid Linear connector as a revenue route, and this file never says whether its findings bear on R5. The trigger and write-back of §3 are that connector, and §2 says Linear absorbs common layers. Correct the sentence and add one line on R5.
7. **Miscited trust problem.** §3.4 says the human estimate "answers the trust problem in `03 → §4` item 5 and `README.md → §7` risk 4". Both are about the **numerator**: review cost depends on how reviewers write, and the rate reads 100% with no review. The human estimate checks the **denominator**, the planner grading its own size. That trust problem is real but not stated in those places. Reword it as a new point (Inference) rather than citing items that say something else.
8. **minware also reads Linear agent sessions with token spend.** The Linear listing (`linear.app/integrations/minware`, fetched) mentions "agent sessions with token spend" and AI impact and cost allocation, besides cycle time, WIP and sprint completion. With Larridin, that makes a second vendor measuring agent work over Linear. Add it to the §1 table and to the "Larridin is the closest" inference and §5.

## Nice to Have

1. **Jellyfish.** Its Linear listing and blog do not mention cycle or lead time; drop "cycle and lead time" or cite another page. The agents directory also lists a **Jellyfish Agent**, which collects DevEx feedback, not cost analytics. Name it, and answer `05` OQ8 on its price (or say none is published).
2. **Insights citations.** Burn-up charts (2023-06-15) are cited to the 2023-03-23 Insights changelog, which does not mention them; cite the right entry. Say that Dashboards are Enterprise-only (`05 → §2`), because it bears on "what Linear absorbed" and on who has it. The coding-sessions changelog does not say "draft PRs"; the docs page does (`05 → §4.2`).
3. **Resolve the tension with fork 05 before the merge.** `05 → §3` says Linear's Effort "sums estimates, the same quantity DevScene's success rate uses as its denominator". This file (§3.4) says the two cannot be mapped. This file is the better argument; note the disagreement for the merging session.
4. **Admins may gate form i.** Linear gates third-party app management to Basic and above (`05 → §2`), so a manager's personal key or OAuth app may need an admin's leave. Add one line under form i.
5. **Name a third relay route.** §4.4 could add the adopter-run relay service (Hookdeck's Cyrus guide) beside a Cloudflare Worker or tunnel, a relay with no server of the adopter's own.
6. **Clarify the "E-like" sentence.** "Project updates by a GitHub Action fit E-like CLI code, which breaks the brief" holds only if the update writer is paid. A free one is free core. Say which.
7. **Caveat the ≈147 points per branch.** The figure comes from this repository's own self-adopted runs; an adopter's branches may size differently.
8. **Length.** The file runs 3,456 words, over `_linear_brief.md`'s 1,500–3,000. The §3.2 table cells can be cut.
