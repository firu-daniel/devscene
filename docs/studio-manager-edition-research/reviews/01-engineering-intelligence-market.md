# Review — 01-engineering-intelligence-market.md
verdict: PASS

Checked: 12 repository citations and 16 web claims, 2026-12-03. Repository citations that held: `09-acquisition.md:48` (the DX row); `scripts/run-analytics.sh` header; `scripts/lib/run-analytics-report.jq:12-129` (the document, rollup and markdown header); `scripts/remote-run.sh:290`, `:1624`, `:1734` (the `devscene: running` / `devscene: paused` labels and `STATE_LABEL_PREFIX`); `scripts/autonomous-watcher.sh:41-53` (park resume and the park-loop guard); `plugin/samples/sample_statistics.md` → `## Summary`, `## Counts breakdown` (the `success_rate` formula and Major 15 / Minor 5 / Trivial 2); `plugin/agents/statistics-plan-writer.md` (the severity rubric); `docs/paid-team-layer-research.md` → `### Enforcement without hosting` (counting the distinct users who start runs); `docs/scene-integration-layer-research/README.md` → R3.7 and R4.1–R4.3; issue #494 (still open, as stated). Web claims that held: LinearB $29 / $59, annual only, 50+ / 100+, GitHub Cloud only on Essentials, 45-day trial, EU hosting +20% (linearb.io/pricing). Swarmia $45 / $55, the four modules at $5 / $9 / $18 / $23, free up to 9 developers, 50% / 30% startup discounts (swarmia.com/pricing). Haystack $20 per member, under 100 / 100+, 14-day trial, no source-code access. Span's per-contributor pricing with free viewers, and "Harness Health", "Traces are the new unit of work", "103 teams" and "AI platform leaders" (span.app). Waydev's custom quotes, the unexplained $899, 5 / 20 / unlimited free seats, 90-day refund, and AI Impact, AI ROI and agents on Premium and up. Faros Desktop free, macOS, published 2026-11-17, with the organisation seeing nothing unless the user connects. DX's daemon, "does not use an LLM or a heuristic", Claude Code subagent lineage and full sessions by default (docs.getdx.com). Requirements / Steering / Scope and the "estimated net dollar figure" (atlassian.com). Swarmia's agent metrics, its detection of Claude Code GitHub Actions and the bot-account fallback (help.swarmia.com). Jellyfish's Claude Code dashboard, with the data method not stated. GitKraken "From $9/contributor/mo" with custom SQL marked "Roadmap". Pull Panda on 2019-06-17, "thousands of teams", made free, price undisclosed (GitHub blog). Swarmia's $11M Series A on 2025-06-18. Appfire ← Flow on 2025-02-05: confirmed by search (the Appfire page returned 429 to this reviewer). The Business Wire page returned 403 to this reviewer, so the named DX customers were not re-checked. Statement kinds are labelled honestly throughout, the commercial claims carry sources or are marked "not found", and the verdict's hedges match the evidence.

## Must Fix

None.

## Should Fix

1. **§6.5 says no low-price self-serve seller exists in the category, but several publish self-serve prices.** "A self-serve key at a low price is the only motion that fits, and no precedent found shows it earning in this category." The file's own table shows GitKraken Insights. Its comparison page says pricing is published and needs no sales call. Haystack sells $20 per member with a 14-day trial and no card. Axify publishes Pro at $29 per active contributor a month, annual ([axify.io/pricing](https://axify.io/pricing)). What is missing is *revenue* for those self-serve sellers, not the motion itself. Reword: self-serve, published-price sellers exist (GitKraken, Haystack, Axify); none publishes what that motion earns. In §6.5 and the verdict, also tone down "the market sells by demo, trial and annual contract to organisations with 50 or more developers". That describes LinearB's floor, not the whole market: Swarmia is free under 10 developers and Haystack targets "teams under 100".

2. **Material vendors missing from §2: Weave, Typo and Axify.** The brief asks for "others found". This reviewer's single search found three more, none of which changes the verdict, but they belong in the tables:
   - Axify: $29 per active contributor a month, annual (official page, Documented).
   - Typo: bills "active Git developers only"; "Access to view Typo dashboard is free, and you can add as many admins/managers as you like" ([help.typoapp.io](https://help.typoapp.io/typo-help-docs/faqs/pricing-faq/how-does-the-pricing-work), Documented). This strengthens the file's "viewers free" norm.
   - Weave: an AI-era engineering-analytics start-up. Pro is about $50 per engineer a month per a Sacra page (Unverified).

   Add them, or name them under "searched and not added".

3. **`10-market-demand.md` → `## 9.` does not say what §6.5 cites it for.** §6.5 says "A solo maintainer cannot run that motion at scale (`10-market-demand.md` → `## 9.`)". §9 says the niche's size cannot be measured, that reach is untested because nothing has been promoted (R3.7), and that the evidenced routes are services and per-seat training. It says nothing about a demo-and-contract sales motion. Mark the sentence as this file's Inference, or cite something that states it.

4. **The verdict's "small buyer pool" should name its basis, so it does not read as today's low adoption (R3.7).** The structural argument is sound: the data exists only where DevScene runs, so the pool is a subset of DevScene adopters. But "the evidence points to a small buyer pool" sits next to §5's "unpromoted and few". The brief → `## Settled framing` says to read low numbers as no promotion, not as rejected demand. Say that the pool is bounded by DevScene adoption, whose size under promotion is untested. That is what the evidence shows.

5. **Span "No free plan" is labelled Documented, but the page does not say so.** span.app/pricing lists no free plan, and its FAQ "Can I try Span before committing?" has no visible answer. Write "No free plan listed" in §2.1.

6. **The lead on DevScene appearing in Swarmia (§5 last bullet, Open question 2) is checkable in this repository, and it points to "probably not by default".** DevScene's Actions workflows commit as `github-actions[bot]`:
   - `cli/templates/github/workflows/devscene-trigger.yml:157-158`
   - `cli/templates/github/workflows/devscene-run.yml:819`, `:1308`
   - `devscene-control.yml:311-312`

   Swarmia's built-in cloud-agent detection names "Claude Code GitHub Actions", the `@claude` action, by PR or first-commit author. Custom agents must be configured, and they are credited to a person only through a non-bot `Co-authored-by` trailer on the first two commits or through the agent's own GitHub assignment (help.swarmia.com). Add this as the lead the trial account would confirm or refute. "May already show up" overstates it.

## Nice to Have

1. **Upgrade three Unverified or Inference labels that primary sources settle.**
   - LinearB's page states "Minimum billable users: 50 / 100", so the $17,400 floor in §2.1 rests on a Documented minimum, not an inference.
   - Swarmia's own Series A post says it has grown to "nearly 50 people", so only the ARR needs Sacra.
   - Middleware's licence is Apache-2.0 with 1,635 stars per the GitHub API (`gh api repos/middlewarehq/middleware`, 2026-12-03). Neither needs to be Unverified.

2. **DX's "background or cloud agents" sentence merges two statements.** The docs say that cloud-hosted agent activity is "not currently captured". Separately, they say that "Agents without a native integration are not attributed — code they produce is counted as human-authored". Quote them separately.

3. **Appfire Flow: add Pluralsight's own "Looking for Flow?" help article** ([help.pluralsight.com](https://help.pluralsight.com/hc/en-us/articles/36862205536148-Looking-for-Flow)). Next to the 404 pricing page, it is a primary record of the hand-over.

4. **One line on Anthropic's terms.** The brief → `## Settled framing` asks forks to confirm that a view which only reads records does not touch them. §5's records are all files and labels DevScene writes, so a sentence saying so would close the point, or would hand it to fork 03 or 04 explicitly.
