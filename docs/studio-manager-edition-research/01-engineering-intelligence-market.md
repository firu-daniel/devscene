# Studio manager edition research — the engineering-intelligence market

**Who reads this:** the maintainer deciding whether a manager edition of DevScene Studio can earn money, and the synthesis that follows these forks. **It owns:** the paid precedent closest to that idea, the "engineering intelligence" or developer-productivity analytics market. For each vendor found, it covers prices and tiers, what is free and what is gated, who buys, data sources, deployment and AI-agent measurement. It also covers small sellers in the space, and what DevScene's records could show that these vendors cannot. **It does not own:** the law on measuring work that leads to a person (fork 02), the free dashboards Anthropic, GitHub, Cursor and OpenAI already give managers (fork 03), or Studio's licence, signing and billing (fork 04).

## How this was researched

Pages were retrieved on **2026-12-03** with web search and page fetches. Vendor pricing pages, vendor docs and acquisition announcements were preferred. Where only an aggregator or a competitor's page carries a figure, the claim is marked Unverified.

This repository was read for DevScene's own records: `scripts/run-analytics.sh` (header), `scripts/lib/run-analytics-report.jq` (header), `plugin/agents/statistics-plan-writer.md` and `plugin/samples/sample_statistics.md`. Earlier research was read for context: `docs/paid-team-layer-research.md` → `### The free / paid line`, `docs/scene-integration-layer-research/README.md` → `## Maintainer rulings (2026-12-03)`, `09-acquisition.md` and `10-market-demand.md`.

Three kinds of statement, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented:** a source states it; the URL or path is given.
- **Inference:** this file's own conclusion.
- **Unverified:** only secondary sources, or sources that disagree.

**Pages that failed.** `https://www.pluralsight.com/product/flow/pricing` returned 404. `https://www.vendr.com/buyer-guides/jellyfish` returned 403, so Vendr figures below come from search-result text only. The Jellyfish and DX pricing pages loaded but publish no prices. A search result for Dealroom carried an embedded instruction aimed at language models; it was ignored and Dealroom is not used as a source.

---

## 1. The answer in brief

- **The market is real, crowded and consolidating.** Atlassian paid about $1B for DX, which had raised under $5M (`09-acquisition.md:48`, Documented there). Appfire bought Pluralsight Flow in February 2025 ([Appfire](https://appfire.com/newsroom/appfire-acquires-flow), Documented).
- **Published prices run from $9 to $59 per tracked developer a month**, billed annually. Minimum seat counts and sales-led quotes are common.
- **Vendors bill per tracked developer, not per viewer.** Managers and executives who only read dashboards are free at Span, Waydev, LinearB, Swarmia and Typo. A "manager edition" priced per manager would run against this norm (Inference).
- **Every vendor now sells AI-impact measurement, and several read Claude Code directly.** DX runs a local daemon on developer machines that scores agent sessions. Faros launched a free macOS desktop app that reads agent session files on 2026-11-17. Span sells a "Harness Health" module that ranks improvements to a team's agent harness.
- **What only DevScene's records can show** is how DevScene's own process went: planned story points against user-review cost, reviewer findings before a human saw the branch, parks, pauses, gate rounds and cost by agent role. That data exists only for DevScene adopters, so the buyer pool is DevScene adopters' managers (Inference).
- **No solo seller in this space with published revenue was found.** The nearest solo precedent, Pull Panda, was bought by GitHub for an undisclosed sum and made free.

---

## 2. The vendors

### 2.1 Prices, tiers and what is free

| Vendor | Published price | Free | Gated behind the top tier | Source |
|---|---|---|---|---|
| **LinearB** | Essentials $29 per user a month, Enterprise $59; annual only | No free tier. 45-day trial. Unlimited non-billable users | Forecasting, resource allocation, cost capitalisation, custom metrics, on-prem agent, GitLab/Bitbucket/Azure DevOps, Jira, Slack | [linearb.io/pricing](https://linearb.io/pricing), Documented |
| **Swarmia** | Standard $45 per developer a month, Enterprise $55; annual. Add-ons: AI adoption & cost $5, surveys $9, capitalisation $18, productivity & AI impact $23 | **Free under 10 developers**, all Standard features except HRIS and Swarmia AI. Startup discounts 30–50% in year one | On-prem integrations, HRIS, professional services, SLAs | [swarmia.com/pricing](https://www.swarmia.com/pricing/), Documented |
| **Haystack** | Growth $20 per member a month, annual; Enterprise custom | No free tier. 14-day trial | On-prem, self-hosted GitHub/GitLab Enterprise, custom integrations | [usehaystack.io/pricing](https://www.usehaystack.io/pricing), Documented |
| **GitKraken Insights** | "From $9/contributor/mo" | Not stated | Not stated; custom SQL is "Roadmap" | [gitkraken.com](https://www.gitkraken.com/insights/competitors/insights-vs-dx), Documented (vendor comparison page) |
| **Waydev** | Pro, Premium, Enterprise: custom quotes. The page also shows "$899" a year, which conflicts | No free tier. Trial, proof of concept, 90-day money-back. 5 / 20 / unlimited free manager seats | AI Impact, AI ROI and agent tracking are Premium and up; self-hosting, SSO, on-prem Git are Enterprise | [waydev.co/pricing](https://waydev.co/pricing/), Documented; the $899 figure is Unverified |
| **Span** | Per contributor, no figure | No free plan listed. Viewers (PMs, executives) are free | Single-tenant deployment, forward-deployed engineers | [span.app/pricing](https://www.span.app/pricing), Documented |
| **Jellyfish** | Not published: "based on number of seats and specific modules" | No | Modules: AI Impact, Developer Productivity, DevFinOps | [jellyfish.co/pricing](https://jellyfish.co/pricing/), Documented |
| **DX (Atlassian)** | Not published; contracts start at one year | No | Not published | [getdx.com/pricing](https://getdx.com/pricing/), [atlassian.com](https://www.atlassian.com/collections/software/dx), Documented |
| **Faros AI** | Faros Desktop free; Control Plane custom and "consumption-based, scaled to AI usage" | **Faros Desktop, free macOS app** for individuals | Linking desktops, budgets and policies, ROI | [faros.ai/pricing](https://www.faros.ai/pricing), Documented |
| **Pluralsight Flow → Appfire Flow** | About $50 per user a month (aggregators); older $499–$699 per contributor a year | No | Not checked | Unverified ([pensero.ai](https://pensero.ai/blog/pluralsight-flow-pricing), [TrustRadius](https://www.trustradius.com/products/pluralsight-flow/pricing)); Pluralsight's page 404s |
| **Axify** | Pro $29 per active contributor a month, annual; Enterprise quoted. Self-serve sign-up on Pro | No free tier. 14-day trial, no card. Inactive contributors not billed | SSO, audit log, data export, proxy agent, custom integrations | [axify.io/pricing](https://axify.io/pricing), Documented |
| **Typo** | No figure on the help page; billed for "active Git developers only" | "Access to view Typo dashboard is free, and you can add as many admins/managers as you like" | Not checked | [help.typoapp.io](https://help.typoapp.io/typo-help-docs/faqs/pricing-faq/how-does-the-pricing-work), Documented |
| **Weave** | Pro about $50 per engineer a month; Enterprise custom | Free Starter tier | Not checked | Unverified ([sacra.com](https://sacra.com/research/weave), [peerlist.io](https://peerlist.io/sammytourani/project/weave)); Sacra also gives $25–$40 a seat; the official page was not reached |
| **Apache DevLake** | Free, Apache-2.0, self-hosted, Grafana dashboards | Everything | — | [devlake.apache.org](https://devlake.apache.org/), Documented |
| **Middleware** | Open core Apache-2.0 on GitHub (1,635 stars) plus a cloud product | The open-source DORA tool | Cloud product, terms not checked | [GitHub README](https://raw.githubusercontent.com/middlewarehq/middleware/main/README.md); licence and stars from `gh api repos/middlewarehq/middleware`; Documented |

**Contract sizes from transaction data** (all Unverified, search-result text from aggregators):
- Jellyfish: Vendr's buyer guide shows about $84,000 average contract value over 30 deals; an older Vendr guide gives $15,000–$200,000 with about $58,000 average ([vendr.com](https://vendr.com/buyer-guides/jellyfish-co)).
- DX: Vendr shows a median of $53,760 a year ([vendr.com](https://www.vendr.com/buyer-guides/dx)). An AWS Marketplace listing shows a 12-month contract at $15,000 plus usage ([AWS](https://aws.amazon.com/marketplace/pp/prodview-uzmgn2hdomuqa)); not fetched.
- Swarmia: Vendr shows a median around $21,600 for 50 developers on Standard ([vendr.com](https://www.vendr.com/marketplace/swarmia)).

LinearB's page states minimum billable users of 50 (Essentials) and 100 (Enterprise) (Documented). **Inference:** its smallest commitment is therefore 50 × $29 × 12 = $17,400 a year, and the Swarmia median sits in the same range. The market has two motions side by side. Larger vendors sell five-figure annual contracts through sales calls (LinearB, Jellyfish, DX). Others publish a price and sign teams up self-serve, with a trial and no sales call: GitKraken Insights, Haystack, Axify, and Swarmia's free tier for under 10 developers. None of the self-serve sellers publishes what that motion earns.

### 2.2 Who buys

| Vendor | Stated buyer | Source |
|---|---|---|
| LinearB | "Teams with 50+ developers" (Essentials), "100+" (Enterprise) | [linearb.io/pricing](https://linearb.io/pricing), Documented |
| Haystack | Growth for "teams under 100 engineers", Enterprise for 100+ | [usehaystack.io/pricing](https://www.usehaystack.io/pricing), Documented |
| DX | "R&D leaders"; 350+ enterprises such as Dropbox, Block, Pinterest, BNY; most also Atlassian customers | [getdx.com/pricing](https://getdx.com/pricing/); [Business Wire](https://www.businesswire.com/news/home/20251110683591/en/Atlassian-Completes-Acquisition-of-DX-Advancing-Engineering-Intelligence-for-Enterprises/), Documented |
| Jellyfish | R&D teams "of all sizes"; DevFinOps for R&D and finance together | [jellyfish.co/pricing](https://jellyfish.co/pricing/), Documented |
| Span | "AI platform leaders" for Harness Health | [span.app](https://www.span.app/), Documented |
| Swarmia | Free below 10 developers, paid from 10 | [swarmia.com/pricing](https://www.swarmia.com/pricing/), Documented |

**Inference.** The buyer is an engineering executive (VP Engineering, CTO, head of platform) at a company with dozens to thousands of developers. Finance is a second buyer where capitalisation and R&D tax reports are sold (Jellyfish, Swarmia, LinearB). Frontline leads use the product but rarely sign.

### 2.3 Data sources and deployment

| Vendor | Data sources | Deployment |
|---|---|---|
| LinearB | Essentials: **GitHub Cloud only**. Enterprise adds GitLab, Bitbucket, Azure DevOps, Jira, Slack, Teams | Cloud; on-prem agent on Enterprise; EU hosting +20% |
| Swarmia | GitHub, GitLab, GitHub Actions, Jira, Linear, Shortcut, Azure Boards, Slack, Teams, HRIS; AI tools Copilot, Cursor, Claude Code, Codex, CodeRabbit | SaaS; on-prem connectors on Enterprise |
| Haystack | GitHub, GitLab, Bitbucket; metadata only, "doesn't store, read, or access source code" | SaaS; on-prem on Enterprise |
| Waydev | GitHub, GitLab, Bitbucket, Azure DevOps, Gerrit, Jira, ClickUp, CI/CD | Cloud; self-hosted on Enterprise |
| Span | GitHub and GitLab named; agent traces | Managed cloud; single-tenant or customer cloud on Enterprise |
| DX | Connectors per provider; Claude Code via Enterprise, Console or OTel connectors; plus a **local daemon on developer machines** | SaaS plus the daemon |
| Faros AI | Agent session files on the Mac (Desktop); Control Plane sources not listed | Desktop app plus SaaS, hybrid or on-prem |
| Apache DevLake | Many plugins (GitHub, GitLab, Jira, Jenkins…) | Self-hosted Docker or Helm |

Sources: the pricing pages in §2.1; [docs.getdx.com AI Code Insights](https://docs.getdx.com/ai-code-insights/overview/); [Faros Desktop launch](https://www.faros.ai/blog/introducing-faros-desktop-get-more-from-the-ai-you-already-pay-for). All Documented.

**Inference.**
- A GitHub-only product is a real, sellable entry tier: LinearB's cheaper plan is GitHub Cloud only.
- Every paid vendor holds the data on its own servers. No vendor found sells a manager-side desktop app that reads GitHub with the manager's own login. Desktop software in this market is a *collector* on developer machines (DX daemon, Faros Desktop), not a manager's viewer.
- That makes a Studio manager edition unusual in form. It avoids hosting, but managers in this market are used to a shared web dashboard, Slack digests and exported reports.

---

## 3. AI-impact and AI-agent measurement

Every vendor found sells it, and it is now the lead message on most pricing pages.

| Vendor | What it measures for AI and agents | Source |
|---|---|---|
| **DX** | AI Code Insights: a daemon on developer machines receives file edits from agents through native hooks, and attributes committed lines to AI "without an LLM or heuristic". Supports Claude Code (CLI and desktop, subagent sessions), Codex, Cursor, Copilot, Gemini CLI, Kiro, Rovo Dev and others. Captures tool, MCP, skill and token use per session. Session capture defaults to **full transcripts**. "Agent Experience" scores each session on Requirements, Steering and Scope. "AI Dollar Impact" gives a net dollar figure. The docs say "Cloud-hosted agent activity is not currently captured", and separately that "Agents without a native integration are not attributed — code they produce is counted as human-authored" | [docs.getdx.com](https://docs.getdx.com/ai-code-insights/overview/); [atlassian.com](https://www.atlassian.com/collections/software/dx); Documented |
| **Swarmia** | Coding-agent view: agent PRs, merged, closed, merge percentage, agent commit percentage, batch size, by team. Detects cloud agents, including **Claude Code GitHub Actions** and Claude Code on the web, by PR or first-commit author. Attributes an agent PR to the person who started it; an agent PR with no human stays on the bot account. Also review-agent metrics and AI cost | [help.swarmia.com](https://help.swarmia.com/measure-the-productivity-impact-of-ai-tools/ai-agent-metrics); [swarmia.com/product/ai-impact](https://www.swarmia.com/product/ai-impact/); Documented |
| **Jellyfish** | Claude Code dashboard: adoption across teams and repositories, usage against cycle time and throughput, comparison with Copilot and Cursor, "Agentic Workflow Insights". Data method not stated | [jellyfish.co](https://jellyfish.co/platform/claude-code-dashboard/), Documented |
| **LinearB** | "AI Impact Measurement" dashboard of AI-driven and human-driven delivery; policy-as-code for agentic code; AI code review | [linearb.io/pricing](https://linearb.io/pricing), Documented |
| **Waydev** | AI adoption, AI impact "from commit to production", AI ROI (tokens, cost, output per tool), coding agents tracked beside people "at no extra per-agent charge" | [waydev.co/pricing](https://waydev.co/pricing/), Documented |
| **Span** | Links agent traces to tickets, PRs and production outcomes; "Traces are the new unit of work"; **Harness Health**: "Rank improvements to your agent harness and development workflows, then measure which ones increase leverage"; benchmarks from 103 teams | [span.app](https://www.span.app/), Documented |
| **Faros AI** | Desktop: session history, usage against daily and monthly limits, "Power Ups" that cut wasted tokens, routing tasks across agents at a limit. Reads Claude Code, Codex, Cursor and Copilot sessions locally; the organisation sees nothing unless the user connects | [faros.ai blog](https://www.faros.ai/blog/introducing-faros-desktop-get-more-from-the-ai-you-already-pay-for), Documented |
| **GitKraken Insights** | AI adoption, productivity correlation, code quality impact | [gitkraken.com](https://www.gitkraken.com/insights/competitors/insights-vs-dx), Documented |
| **Haystack** | None on the pricing page | [usehaystack.io/pricing](https://www.usehaystack.io/pricing), Documented |

**What the vendors measure, in sum (Inference):**
1. **Adoption and spend:** seats used, tokens, cost per tool, team or developer.
2. **Attribution:** which lines, commits or PRs came from an agent.
3. **Outcome proxies:** merge rate, cycle time, throughput and batch size for agent PRs against human PRs.
4. **Session quality**, newest and only at DX and Span: how well an agent session was specified and steered, and which harness changes pay off.

Their unit is the PR, the commit or the session. None of them knows a plan, a planned size, a review verdict inside a run, or a human's post-merge judgement of the agent's work. The nearest is DX's Agent Experience score, which grades the session's context, not the delivered result.

---

## 4. Consolidation, exits and small sellers

### 4.1 Exits and consolidation

| Event | Facts | Status |
|---|---|---|
| Atlassian ← DX | Agreed 2025-09-18, about $1B; closed 2025-11-10; DX joins the Atlassian Software Collection with Jira, Bitbucket, Compass, Rovo Dev; 350+ enterprises | Documented: `09-acquisition.md:48`; [Business Wire](https://www.businesswire.com/news/home/20251110683591/en/Atlassian-Completes-Acquisition-of-DX-Advancing-Engineering-Intelligence-for-Enterprises/) |
| Appfire ← Flow (Pluralsight) | 2025-02-05; Pluralsight had bought GitPrime for $170M in 2019. Pluralsight keeps a "Looking for Flow?" help article pointing away from its own docs | Documented: [Appfire](https://appfire.com/newsroom/appfire-acquires-flow); the help article ([help.pluralsight.com](https://help.pluralsight.com/hc/en-us/articles/36862205536148-Looking-for-Flow)) returned 403 here, its title and existence are from search results; the $170M is press-reported, Unverified |
| Flow end of life | December 2027, per competitor blogs | Unverified ([larridin.com](https://larridin.com/blog/why-appfire-flow-shut-down)); no Appfire notice found |
| Code Climate Velocity | Competitors say it takes no new customers or moved to advisory; Code Climate says it focuses on Velocity | Unverified, sources conflict ([waydev.co](https://waydev.co/migrating-from-code-climate-velocity-a-practical-guide-for-engineering-teams/), [codeclimate.com](https://codeclimate.com/company)) |
| GitHub ← Pull Panda | 2019; Pull Reminders, Pull Analytics, Pull Assigner; "helps thousands of teams"; made free on the Marketplace, then folded into GitHub | Documented: [GitHub blog](https://blog.github.com/news-insights/company-news/github-acquires-pull-panda/). Price undisclosed |

**Inference.** Platform owners buy this category: Atlassian for Jira's customers, GitHub for its own pull-request flow. The pattern for a small product is either an acquisition by the platform it reads, or becoming a free feature of that platform. For DevScene the platforms are GitHub and Anthropic, and fork 03 covers what they already give free.

### 4.2 Small and solo sellers

- **Pull Panda** is the clearest solo precedent. Press reported its LinkedIn page listed the founder, Abi Noda, as the sole employee, about 18 months after launch ([The Register](https://www.theregister.com/2019/06/18/microsoft_pull_panda/); the sole-employee detail is Unverified, second-hand). Its paid subscriptions became free on acquisition ([The Next Web](https://thenextweb.com/news/github-acquires-pull-panda-and-makes-its-code-review-tools-available-for-free)). Its revenue was never published. The same founder later started DX ([Atlassian speaker page](https://events.atlassian.com/team/speaker/1177707/abi-noda), Documented). **Inference:** a one-person GitHub analytics product can win thousands of teams and an exit, but its route was a GitHub Marketplace app sold per team, years before agent analytics existed, and its outcome was being made free.
- **Swarmia**, a small but funded company: $11M Series A on 2025-06-18, having grown to "nearly 50 people" ([Swarmia](https://www.swarmia.com/blog/series-a-funding/), Documented); about $5M ARR per Sacra ([sacra.com](https://sacra.com/research/swarmia), Unverified, third-party estimate).
- **Middleware** sells a cloud product over an Apache-2.0 open-source DORA tool with 1,635 stars (`gh api repos/middlewarehq/middleware`, 2026-12-03, Documented). Revenue not published.
- **orgstats**, an indie GitHub activity report for managers, posted on Indie Hackers in December 2022 ([indiehackers.com](https://www.indiehackers.com/product/orgstats)); no revenue found.
- **Claude Code usage trackers** for individuals (OpenUsage open source; TokenWatch at $1.99 once after a trial) appear in app-store results (Unverified, not checked further). They serve the developer, not the manager.

**Searched and not found:** published revenue or MRR for any solo or two-person engineering-analytics seller (searches: indie hacker engineering metrics MRR; Haystack revenue; Getlatka pages). "No evidence found" is the finding.

---

## 5. What DevScene's records could show that none of them can

DevScene writes these records on the team's own branches and issues:

| Record | What it holds | Source |
|---|---|---|
| `<state_dir>/run_analytics/<branch>/run-analytics.json` and `.md` | Per headless session: cost in USD, tokens (input, output, cache read and write, thinking), cache hit ratio, wall, active and idle time, host-suspend time, requests and rate-limit peaks; engine sessions vs planning-node sessions; sub-agent token sums per agent id; every Run gates round with its gates and test results; refused network calls from the sandbox | `scripts/run-analytics.sh` header; `scripts/lib/run-analytics-report.jq:12-129`, Documented |
| `<state_dir>/branch_statistics/<branch>/statistics.md` | `success_rate` = planned story points minus severity-weighted user-review cost (Major 15, Minor 5, Trivial 2), over story points; task count, review observations, dispositioned points | `plugin/samples/sample_statistics.md` → `## Summary`, `## Counts breakdown`; `plugin/agents/statistics-plan-writer.md`, Documented |
| State labels `devscene: <state>` | `running`, `paused` and further states set on issues by remote runs | `scripts/remote-run.sh:290`, `:1624`, `:1734`, Documented |
| Park and park-loop states | A run that stopped to ask a question, and one whose park-resumes keep parking | `scripts/autonomous-watcher.sh:41-53`, Documented |
| User-review files, review and fix-plan files | Each human observation after the run, with severity | `plugin/samples/sample_statistics.md`, Documented |
| Run summary file | A fixed-structure per-run summary | Issue #494 "plugin feat_run_summary_file", **open**, not built |

**What these allow that the vendors' data does not (Inference):**
1. **Delivered quality against planned size.** `success_rate` relates a human's post-run review cost to the plan's story points. Vendors see merge rate and cycle time; a merged PR that drew fifteen review findings looks the same as a clean one.
2. **Defects caught before a human.** The branch, skeptic, architecture and parity reviewers' Must Fix / Should Fix findings, and the fix rounds they caused, sit in the run's files. Vendors see only the PR's final review comments.
3. **Where the agent needed a person.** Parks (clarification questions), pauses and park loops are a direct "autonomy" measure. Swarmia, for comparison, files an agent PR with no human on the bot account.
4. **Cost by phase and role.** Planning nodes, implementer and reviewer sub-agents, and gate rounds each carry their cost and time. Vendors report tokens per developer, tool or session, not per process phase.
5. **Gate history.** Every Run gates round with pass or fail, and environmental failures kept apart.
6. **Sandbox behaviour.** Refused network calls per session, which no analytics vendor reports.

**Limits of that claim:**
- **The gap is narrowing.** DX already scores agent sessions and captures subagent sessions, tool and skill use. Span sells harness ranking. Faros reads session files locally. Any of them could read DevScene's files if DevScene were common enough to matter (Inference).
- **The data exists only where DevScene runs.** A manager edition reads nothing for a team that does not use DevScene. Its market is a subset of DevScene's adopters, which today are unpromoted and few (SIL R3.7; `10-market-demand.md` → `## 9.`).
- **Managers in this market buy cross-tool views.** Every vendor above compares Copilot, Cursor, Claude Code and Codex in one place. A DevScene-only view answers "how is our DevScene work going", not "what is our AI spend returning" across tools (Inference).
- **`success_rate` is DevScene's own metric**, built on a severity scale its own agent assigns. A buyer would need to trust it before paying for it; no external benchmark exists (Inference).
- **DevScene's Actions runs probably do not show up as agent PRs in Swarmia by default.** Swarmia's built-in detection names "Claude Code GitHub Actions", the `@claude` action, and flags a PR "if the PR or its first commit has been authored by one of the cloud agents listed". Any other agent must be added as a custom AI tool with its author linked. A person is credited only through the "first non-bot author credited in a `Co-authored-by` trailer on the pull request's first two commits", or the first person the agent itself assigned; otherwise the PR "stays attributed to the agent's bot account" ([help.swarmia.com](https://help.swarmia.com/features/ai-tools/cloud-agents), Documented). DevScene's workflows commit as `github-actions[bot]` (`cli/templates/github/workflows/devscene-trigger.yml:157-158`, `devscene-run.yml:819`, `:1308`, `devscene-control.yml:311-312`, Documented). **Inference:** without a custom-tool setup, those PRs read as generic bot PRs, not as Claude Code agent work. A trial account would confirm or refute this.

---

## 6. What the precedent says about a Studio manager edition

All Inference unless marked.

1. **Price anchor.** Engineering-intelligence products charge $9–$59 per tracked developer a month. A narrower, DevScene-only view would sit at or below the bottom of that range. The nearest "AI only" price is Swarmia's AI adoption & cost add-on at $5 per developer a month (Documented, §2.1).
2. **Billing unit.** The norm is per tracked developer with viewers free. For DevScene the natural tracked unit is the person who starts runs, which `docs/paid-team-layer-research.md` → `### Enforcement without hosting` already proposes counting. Per run is excluded (R4.3).
3. **Free threshold.** Swarmia is free under 10 developers. A free tier for small teams is an accepted pattern, and it matches PTL's rule that what one person needs stays free.
4. **Form.** No vendor sells a manager-side desktop viewer. A Studio edition keeps the no-hosting advantage, but fork 04 should weigh that managers expect a link they can share and a scheduled report.
5. **Sales motion.** Two motions coexist (§2.1): sales-led annual contracts (LinearB, Jellyfish, DX) and published self-serve prices with a trial (GitKraken Insights, Haystack, Axify, Swarmia's free tier). This file's Inference is that a solo maintainer cannot run the sales-led motion, so a self-serve key at a published price is the motion that fits. Self-serve sellers exist in the category; none publishes what that motion earns.
6. **Positioning.** "Delivery quality of agent work, measured against plan" is a claim no vendor makes. "Harness health" is the nearest, and Span already uses those words.
7. **Exit.** If the edition ever earned, the DX shape (`09-acquisition.md`) is the ceiling: a platform buying customers and a measured AI outcome. It is not a plan.
8. **Anthropic's terms.** Every record in §5 is a file, label or comment DevScene has already written to the team's branches and issues. A view that only reads them makes no Claude call and carries no Claude credential, so it does not touch how Claude is called (Inference). Whether any edition feature would call Claude, for example a summary written by a model, is fork 03's and fork 04's to settle against `docs/paid-team-layer-research.md` → `### F2`.

---

## Open questions

1. **Would a DevScene adopter's manager pay for a DevScene-only view when cross-tool vendors exist?** Answerable only by a test with companies: a priced offer to teams already running DevScene.
2. **Do DevScene's Actions runs appear in Swarmia, LinearB or Jellyfish as agent PRs?** The lead (§5) is "not by default in Swarmia", because DevScene commits as `github-actions[bot]`. A trial account on one vendor with a test repository confirms or refutes it.
3. **What are DX's and Jellyfish's actual list prices per developer?** Only the vendors' sales teams, or a quote request, can confirm; all figures here are aggregators'.
4. **Is Appfire Flow really ending in December 2027?** Appfire.
5. **Would a vendor such as DX, Swarmia or Span ingest DevScene's `run_analytics` and `branch_statistics` as a connector?** That would make DevScene a data source rather than a competitor. The vendors' partner teams could answer.
6. **What did Pull Panda earn before GitHub bought it?** Only its founder.
7. **Does Faros Desktop read Claude Code headless sessions of the kind DevScene runs?** A test on a Mac running DevScene.

## Fork verdict

The engineering-intelligence market is a real paid precedent, at $9–$59 per tracked developer a month and five-figure annual contracts, and AI-agent measurement is now its lead product (high confidence, from vendor pricing pages and docs). Its buyers are engineering executives at organisations from under ten to thousands of developers, reached through sales-led annual contracts or published self-serve prices, and its products are cross-tool SaaS with viewers free. DevScene's records can show what no vendor shows: delivered quality against planned size, reviewer findings before a human, parks and cost by phase (medium-high confidence, from this repository). But that data exists only for DevScene adopters, the vendors are moving into session and harness quality, and no solo seller in the category with published revenue was found. As a precedent, the market supports a low-priced, self-serve, per-starter, free-for-small-teams add-on for teams already on DevScene. Self-serve sellers exist in the category, but none publishes what it earns, so the precedent does not show that such an add-on sells. The buyer pool is bounded by DevScene's adoption, whose size under promotion is untested (medium confidence). The cheapest next step is a priced offer to existing adopters' leads and a check whether DevScene runs already show up in a vendor's agent view, before any build.

## Review response

Answers `reviews/01-engineering-intelligence-market.md`. Every addition was checked against its source on 2026-12-03.

| Finding | Outcome |
|---|---|
| SF1: self-serve sellers exist; "50 or more developers" overstated | Applied. §2.1's closing paragraph and §6.5 now name both motions: sales-led (LinearB, Jellyfish, DX) and self-serve with published prices (GitKraken Insights, Haystack, Axify, Swarmia's free tier). They say no self-serve seller publishes earnings. The verdict's buyer sentence was widened to match |
| SF2: Weave, Typo and Axify missing | Applied. Axify is Documented from axify.io/pricing. Typo's billing unit and free viewers are Documented from its help page, which also joins §1's viewers-free list. Weave is Unverified: Sacra and Peerlist give $50, Sacra also gives $25–$40, and the official page was not reached |
| SF3: `10-market-demand.md` → `## 9.` does not support §6.5 | Applied. The citation was removed, and the sentence is now marked as this file's Inference |
| SF4: "small buyer pool" reads as today's low adoption | Applied. The verdict now says the pool is bounded by DevScene's adoption, whose size under promotion is untested |
| SF5: Span "No free plan" not stated by the page | Applied. Now "No free plan listed" |
| SF6: whether DevScene shows up in Swarmia can be checked | Applied. §5 now carries the lead "probably not by default". It quotes Swarmia's cloud-agent and co-author rules, verified on help.swarmia.com, and the `github-actions[bot]` identity at the four cited workflow lines, verified in this repository. Open question 2 now frames this as the lead to test |
| NH1: three labels upgraded | Applied. LinearB's minimum billable users is now Documented. Swarmia's "nearly 50 people" is Documented from its own post, with only the ARR still Unverified. Middleware's Apache-2.0 licence and 1,635 stars are Documented via `gh api` |
| NH2: DX's two statements merged | Applied. Both sentences are now quoted separately, verified on docs.getdx.com |
| NH3: Pluralsight's "Looking for Flow?" article | Applied in part. Added to the Flow row, but the article returned 403 here, so only its title and existence are cited, from search results |
| NH4: one line on Anthropic's terms | Applied. §6.8 says why a records-only view does not touch them (Inference), and hands any feature that would call Claude to forks 03 and 04 |

The verdict did not move. Its wording changed in two places: the buyer and sales motion, and the basis for the buyer pool.
