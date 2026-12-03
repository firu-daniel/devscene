# Studio manager edition research — what managers already get, and what only DevScene's records add

**Who reads this:** the maintainer deciding whether a manager edition of DevScene Studio has something to sell, and whoever writes this research's synthesis. **It owns:** what AI coding vendors' own dashboards and analytics APIs already show a lead or manager (Claude Code and Claude Code Review, the Anthropic Console, GitHub Copilot, Cursor, OpenAI Codex, Devin, GitHub's repository Insights); every record DevScene writes that a manager view could read; which metrics only DevScene can produce; and which records are missing, or too per-branch to roll up across repositories and members today. **It does not own:** the engineering-intelligence market and its prices (fork 01), the law on measuring work that can be traced to a person (fork 02), or Studio's form, licence and billing (fork 04).

## How this was researched

- **Web, retrieved 2026-12-03.** Primary vendor documentation, fetched page by page: `code.claude.com/docs/en/analytics`, `/code-review-costs` and `/monitoring-usage`; `platform.claude.com` (Claude Code Analytics API, Usage and Cost API, Enterprise Analytics API reference); `claude.com/pricing`; `docs.github.com` (Copilot usage metrics concepts, reference and REST pages, Copilot plans, repository graphs); the GitHub changelog for Copilot metrics GA; Cursor's team analytics page and its 2026-08-14 blog post; OpenAI's Codex governance page and workspace-analytics help article; Devin's v3 session metrics reference. Web searches filled the gaps where a page did not state roles or prices.
- **Pages that failed or were partial.** `cursor.com/docs/account/teams/analytics` redirected (308) to `docs.grok.com/build/agents-window/account/teams/analytics`, a page branded "Grok Build". `developers.openai.com/codex/enterprise/governance` redirected to `learn.chatgpt.com/docs/enterprise/governance`, which lists no roles, metrics or fields. The Codex API reference at `chatgpt.com/public/admin/api-reference` was not retrieved. The Enterprise Analytics API reference was read only in its first 100,000 characters. `github.com/features/copilot/plans` shows no Business or Enterprise price, but `docs.github.com/en/copilot/get-started/plans` does.
- **Not searched:** Amazon Q Developer / Kiro, Google Gemini Code Assist / Jules and Factory. Their team analytics are not covered here.
- **This repository.** The working copy on `chore_studio_manager_edition_research`: `scripts/run-analytics.sh`, `scripts/lib/run-analytics*.jq`, `plugin/agents/statistics-plan-writer.md`, `plugin/instructions/`, `docs/github-run-control.md`, `docs/remote-execution.md`, the run-artifact tree `harness-runs/` and its READMEs, and issue #494. Counts over `harness-runs/` were taken with `jq`, `grep` and `awk` on 2026-12-03.
- **Studio, read-only:** `/Users/daniel/Work/devscenestudio/research/` and `firu-daniel/devscenestudio` issue #1, read through `gh`.
- **Statement kinds** follow `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (the source is named), **Inference** (my conclusion), **Unverified** (only secondary sources, or sources disagree).
- **About the repository numbers.** `harness-runs/` holds this repository's own self-adoption runs. They show that a roll-up can be computed from committed files. They are not evidence of how well DevScene works for anyone else.

## 1. What managers already get without DevScene

### Summary table

| Product | What it shows a manager | Finest granularity | Who sees it | Tier needed |
|---|---|---|---|---|
| Claude Code analytics (claude.ai) | Active users, sessions, lines accepted and accept rate. With the GitHub app: merged PRs and lines "with Claude Code", PRs per user, a top-10 leaderboard, CSV export of all users | Per user, per day | Admins and Owners | Team (standard seat $20/month annual, premium seat $100) or Enterprise ($20/seat + usage at API rates, at least 20 seats) |
| Claude Code Review analytics | PRs reviewed, findings by severity, comments auto-resolved because a developer addressed them, per-repository and per-PR breakdown with estimated cost | Per repository, per PR, per day | Organisation analytics (`claude.ai/analytics/code-review`) | Billed through usage credits on a claude.ai organisation |
| Claude Enterprise Analytics API | Per-user, per-day Claude Code commits, PRs, sessions, lines and per-tool accept/reject counts; cost rows groupable by model, product and RBAC group | Per user, per day | A key with `read:analytics` | Enterprise only |
| Claude Code Analytics Admin API (Console) | Per-actor daily sessions, lines, commits and PRs made through Claude Code, per-tool accept/reject counts, tokens and estimated cost by model | Per user or API key, per day | Admin API key | A Console organisation. Excludes sign-ins with a subscription |
| Anthropic Console and the Usage and Cost API | Lines, accept rate, users, sessions, daily spend, per-member spend; tokens by model, workspace and key; daily cost | 1-minute (usage) or 1-day (cost) buckets | `UsageView` roles; Admin API key | Console organisation |
| Claude Code OpenTelemetry | Sessions, cost, tokens, lines, commits, PRs, edit decisions, active time; events; custom attributes such as `team.id` | Per event, per session, per user | Whoever runs the collector. An admin sets it through managed settings, and a developer can set it in their shell or `~/.claude/settings.json` | "Works on any plan" |
| GitHub Copilot usage metrics | Adoption, engagement, accept rate, lines, PR lifecycle. Per repository: PRs created and merged by the cloud agent, its median time to merge, code-review comments addressed and their severity, merged PRs with no later human change request | Enterprise and organisation; per user, per repository and per user-team via the API | Enterprise owners, billing managers, the "View … Copilot Metrics" roles; organisation owners for organisation reports | Copilot Business ($19/seat/month) or Enterprise ($39); a policy must be on |
| Cursor (now branded Grok Build) | AI share of committed code, agent edits, tab completions, messages, active users, leaderboard, repository and cloud-agent views; per-commit AI attribution through the API | Per user, per day; per commit | Admins see everyone; members see their own data, and others on the Usage Leaderboard | Team and Enterprise; APIs on Enterprise only |
| OpenAI Codex | Adoption, usage and Code Review feedback; an Analytics API and a separate Compliance API | Workspace; per user (**Unverified**) | Workspace admins, owners, analytics viewers | ChatGPT Enterprise / Edu (Business **Unverified**) |
| Devin (Cognition) | Sessions created by size (xs–xl) and by origin; sessions with merged PRs, overall and by size; average ACUs per session | Enterprise account, filterable by playbook | `ViewAccountMetrics` permission | Enterprise |
| GitHub repository Insights | Pulse, contributors, commits, code frequency, traffic; "repository insights" for PR activity and Copilot code review | Per repository | Repository readers | Free on public repos; Pro, Team or Enterprise Cloud on private ones |

### Claude Code, Claude Code Review and the Anthropic Console

- **Documented** (https://code.claude.com/docs/en/analytics): the dashboard shows "lines of code accepted, suggestion accept rate, daily active users and sessions". With the GitHub app it adds "PRs and lines of code shipped with Claude Code assistance", a leaderboard and CSV export. "Admins and Owners can view the dashboard." Contribution metrics are in "public beta" and cover github.com only. They match merged-PR lines to sessions "from 21 days before to 2 days after the PR merge date", and are "deliberately conservative". On the Console, a `UsageView` role sees spend per member, and these figures "are estimates for analytics purposes". The Enterprise Analytics API "is not available on the Teams plan".
- **Documented** (https://code.claude.com/docs/en/code-review-costs → `## View usage`): `claude.ai/analytics/code-review` shows "PRs reviewed", spend, a "count of review comments that were auto-resolved because a developer addressed the issue", a "daily count of findings by severity level", and a "Repository breakdown" with "estimated cost and a per-PR view". Reviews are billed through usage credits.
- **Documented** (https://claude.com/pricing): the Team plan is for "teams of 2 to 150". Standard seats cost $20/$25 (annual/monthly) and premium seats $100/$125. Enterprise is "Seat price + usage at API rates" at US$20/seat, with at least 20 seats.
- **Documented** (https://platform.claude.com/docs/en/build-with-claude/claude-code-analytics-api): `/v1/organizations/usage_report/claude_code` returns, per actor (an email or an API key name) per day: `num_sessions`, lines, `commits_by_claude_code`, `pull_requests_by_claude_code`, per-tool accept/reject counts, and tokens and `estimated_cost` per model. Data lags by up to an hour and calls are free. It "doesn't return" usage from subscription sign-ins.
- **Documented** (https://platform.claude.com/docs/en/api/usage-cost-api): tokens are bucketed at `1m`, `1h` or `1d`, and cost only daily. Per-user Claude Code cost uses `products[]=claude_code&group_by[]=actor` on the newer analytics API. The Admin API "isn't available to organizations on the claude.ai Team plan".
- **Documented** (https://code.claude.com/docs/en/monitoring-usage): OpenTelemetry exports `claude_code.session.count`, `cost.usage`, `token.usage`, `lines_of_code.count`, `commit.count`, `pull_request.count`, `code_edit_tool.decision` and `active_time.total`. Each carries `user.email`, `session.id` and custom attributes. Prompt text and tool details are redacted by default. A repository's own `.claude/settings.json` cannot set the exporter.

### GitHub Copilot

- **Documented** (https://docs.github.com/en/copilot/concepts/copilot-usage-metrics/copilot-metrics): there are four dashboards: usage, code generation ("by users and by agents"), impact ("time to merge … estimated return on investment") and repository insights. Data arrives "within two full UTC days".
- **Documented** (https://docs.github.com/en/copilot/reference/copilot-usage-metrics/copilot-usage-metrics): repository reports carry the following fields:
  - `pull_requests.total_created_by_copilot` and `total_merged_created_by_copilot`, for the cloud agent's PRs;
  - `median_minutes_to_merge_copilot_authored` and `total_copilot_applied_suggestions`;
  - under `copilot_code_review`: `total_comments_addressed`, `review_comments_by_severity` and `total_merged_no_human_change_request_after_review`.

  The docs define two shares to compute from these. The address rate is `total_comments_addressed` / `total_comments_evaluated`. The share of merged PRs with no later human change request is that count over `total_merged_reviewed_by_copilot`. Per-user reports carry flags such as `used_copilot_coding_agent` and CLI totals.
- **Documented** (https://docs.github.com/en/rest/copilot/copilot-usage-metrics): reports come for one day or 28 days, per enterprise, organisation, user, repository and user-team. They start 2025-10-10 and go back up to a year. Enterprise owners, billing managers or "View Enterprise Copilot Metrics" holders can read them, and organisation owners can read organisation reports. **Documented** (https://docs.github.com/en/copilot/get-started/plans): Business costs "$19 USD per granted seat per month", Enterprise "$39".
- **Unverified:** whether organisation owners see the dashboard itself. The GA changelog (https://blog.github.com/changelog/2026-02-27-copilot-metrics-is-now-generally-available/) says "Enterprise and organization-level granularity allows enterprise and organization owners to track adoption and usage trends", but its only access path is "your enterprise account → AI Controls → Copilot → Metrics".

### Cursor

- **Documented** (https://cursor.com/en-US/blog/joining-spacex, 2026-08-14): "Cursor has officially been acquired by SpaceX". The page banner reads "Cursor is now Grok Build". Cursor's analytics docs URL now redirects to a Grok Build page.
- **Documented** (https://docs.grok.com/build/agents-window/account/teams/analytics): "Usage Analytics are available for Team and Enterprise customers." Admins see the whole team. Non-admins see their own data, and selected other users' data on the Usage Leaderboard. It covers AI share of committed code, agent edits, tab completions, messages, active users, and repository and cloud-agent views. History reaches 365 days, and every chart exports to CSV. API access is "Available only for Enterprise customers". AI lines are matched on the device against later commits by the same author.
- **Unverified** (search summaries): an AI Code Tracking API attributes each commit's lines to TAB, COMPOSER or non-AI. Teams costs $40/user/month.

### OpenAI Codex

- **Documented** (https://learn.chatgpt.com/docs/enterprise/governance): there is a Codex analytics dashboard, plus an Analytics API "for programmatic, aggregated Codex reporting". A separate Compliance API "is not an adoption or productivity dashboard". **Documented** (https://help.openai.com/en/articles/10875114-workspace-analytics-for-chatgpt-enterprise-and-edu): ChatGPT Enterprise and Edu workspace analytics track "adoption of ChatGPT, Codex, and Work". "Analytics viewers, workspace admins, and workspace owners" can see them, and the data refreshes "every 1–24 hours".
- **Unverified** (third-party guides and Datadog's integration): the dashboard shows active users per surface, credits and tokens by model, user rankings and code-review activity. The API also returns code-attribution and code-review metrics.

### Devin

- **Documented** (https://docs.devin.ai/api-reference/v3/metrics/metrics-sessions): `GET /v3/enterprise/metrics/sessions` needs "`ViewAccountMetrics` permission at the enterprise level". It returns `sessions_created_count`, `sessions_created_by_size` (`xs`–`xl`), `sessions_created_by_origin` (including `jira`, `linear` and `slack`), `sessions_with_merged_prs_count`, `sessions_with_merged_prs_by_size` and `avg_acus_per_session`. The page does not say how size is assigned.

### GitHub repository Insights

- **Documented** (https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/about-repository-graphs): Pulse, Contributors, Traffic, Commits, Code frequency and Network are available on private repositories with Pro, Team or Enterprise Cloud. Some figures need fewer than 10,000 commits. "Repository insights" shows PR activity and Copilot code-review outcomes. The page describes no view across repositories.

### What the vendors measure, and where DevScene still differs

- **Inference:** most vendors measure **adoption**, **activity volume**, **attribution** and **spend**, per person by default.
- **Documented** (above): some vendors already measure **outcomes of agent work**:
  - Copilot reports the cloud agent's PRs created and merged, their time to merge, and the share of reviewed PRs merged with no later human change request.
  - Claude Code Review reports findings by severity and comments a developer addressed, per repository and per PR, with cost.
  - Devin reports merge outcome by session size and cost per session.

  So "did the agent's work merge, and did a human push back" is partly answered by vendors already.
- **Inference — what remains DevScene's alone:**
  1. a size set **before** the work, as story points in a reviewed plan, rather than a size bucket assigned to a session;
  2. a **severity-weighted cost of the human review rounds** on that work, tied to the planned scope;
  3. **parks**: how often the agent stopped to ask, and how long it waited on a person;
  4. the team's **own gates** (type check, tests) run over the agent's work, with timings;
  5. the harness's **multi-reviewer chain** (code, skeptic, architecture) and its findings, before any human sees the PR;
  6. **process friction** per phase and per agent role;
  7. **cost per planned unit**, split by phase, which needs a plan.

  The vendor signals are tied to a PR or a session. DevScene's are tied to a plan and its phases.
- **Inference:** a manager on Claude Team or Copilot Business already sees seats, sessions, lines, PRs, per-user spend and, partly, agent PR outcomes. A manager edition cannot sell those again.

## 2. What DevScene writes that a manager view could read

| Record | Path and writer | Survives the run? | What it holds | Leads to a person? |
|---|---|---|---|---|
| Run analytics | `<state_dir>/run_analytics/<branch>/run-analytics.json` and `.md`; `scripts/run-analytics.sh` | Committed by the watcher (`scripts/run-analytics.sh:78-83`) | Per session and per run: wall, active, idle and suspended time; cost and cost by model; tokens; cache hit ratio; latency; API retries; permission denials; sub-agents failed or killed; planning-node sessions; refused network calls; Run gates rounds with per-gate and per-test seconds (`scripts/lib/run-analytics-report.jq:26-69`) | Branch only. No actor field; home paths redacted (`scripts/run-analytics.sh:105`) |
| Branch statistics | `<state_dir>/branch_statistics/<branch>/statistics.md`; `statistics-plan-writer` | Committed (`plugin/instructions/plan_orchestration_instructions_autonomous.md:110-120`) | Planned story points; user-review observations weighted Major 15 / Minor 5 / Trivial 2; success rate; dispositioned points; status `pre-` or `post-user-review` (`plugin/agents/statistics-plan-writer.md:70-135`) | Branch; quotes from the reviewer's text |
| Story index | `<state_dir>/story_plans/<branch>_story_plan.md`; `task-plan-writer` | Committed | Tasks with layer and `_(points: <P>)_` (`plugin/samples/sample_story_plan.md:25-27`) | No |
| User-review rounds and fix plans | `<state_dir>/user_reviews/`; the operator | Committed | Free-text observations; Must / Should / Nice classes | Yes: git records who wrote them |
| Code, skeptic and architecture reviews | `<state_dir>/code_reviews/` and siblings; reviewer agents | Committed | Findings by severity section (e.g. `harness-runs/code_reviews/refactor_graphscene_layers_code_review.md:42-61`) | No |
| Flow-progress ledger | `<state_dir>/flow_progress/<branch>_progress.md` | Committed | Phases reached and skipped; run mode | No |
| Clarification digests | `<state_dir>/clarification_digests/<branch>.md` | Committed (`harness-runs/clarifications/README.md:7`) | One block per resolved park: question and ruling | Yes: the ruling is a person's words |
| Park files, run registry, logs, gate logs | `<state_dir>/clarifications/`, `autonomous_logs/`, `test_run_logs/` | **Gitignored** (`harness-runs/README.md:5`) | Open questions, status, pause reasons, transcripts | Machine owner, answerer |
| Improvement observations, plan revisions, dispatch additions | `<state_dir>/improvement_observations/`, `plan_revisions/`, `dispatch_additions/` | Committed | Friction by category, plan-review rounds, prompt additions | No |
| State labels | `devscene: running/parked/paused/done/failed/stopped` | GitHub, current state only (`docs/github-run-control.md:403-405`) | One label per issue and PR | Via the issue and PR |
| Lifecycle and progress comments | The run's issue and PR, by `github-actions[bot]` | GitHub (`docs/github-run-control.md:371-399`) | `launched`, `parked`, `paused`, `failed`, `not_started`, `stopped`, `completed` and others; a four-phase progress comment | Via the issue and PR, and the `DEVSCENE_RUN_ACTORS` allow-list (`docs/github-issue-trigger.md:81`) |
| State bundle | `harness-state` Actions artifact | Expires, at most 400 days (`docs/remote-execution.md:270`) | Status; stall-watchdog restart count (`docs/remote-execution.md:146`) | Via the workflow actor |
| Run summary (#494) | Not built | — | Planned fixed sections, among them **Owed before branch merge** and **Owed after branch merge** (`gh issue view 494`) | — |

**Documented** (`plugin/commands/branch-status.md:44`): `/devscene:branch-status` already reads `total_cost_usd` and `cache_hit_ratio` from run analytics.

**Documented, from `harness-runs/` on 2026-12-03:**
- 180 branches carry `statistics.md`.
- 98 branches carry `run-analytics.json`, written from 2026-10-26 to 2026-12-02, across schemas 1 to 4 (36, 6, 11 and 45 files).
- Joining the two by branch name gives 98 branches, 14,457 planned story points and $5,851 of `total_cost_usd`, about $0.40 per planned point.

**Inference:** the join took one shell loop, so a roll-up within one repository is mechanically possible. On a subscription the dollar figure is Claude Code's API-rate estimate, not money billed.

## 3. Metrics only DevScene can produce

**Inference** throughout, built on §1 and §2.

| Metric | Built from | Nearest vendor signal, and the gap |
|---|---|---|
| Delivery success rate against planned scope | `statistics.md`: planned points minus the severity-weighted cost of user review | Copilot's share of PRs with no human change request, and Devin's merged-by-size counts. Neither has a size planned before the work, or a weight for what was sent back |
| Human review cost per task, by severity | User-review rounds, fix-plan classes, `issue_cost_total` | Claude Code Review and Copilot grade **their own** review comments, not the human round on agent work |
| Cost per planned point, per phase and per agent role | `run-analytics.json` cost and `planning_nodes`, joined with story points | Devin gives cost per session, Claude Code Review cost per PR. Neither splits cost by plan or phase |
| Parks and human wait time | Clarification digests, `parked` events, idle time | None found |
| Run reliability | Retries, denials, failed or killed sub-agents, `failed` and `not_started` events | None found for autonomous runs |
| The harness's own pre-PR review chain | Code, skeptic and architecture review indexes | Claude Code Review and Copilot code review cover the PR, not the agent's internal reviews |
| Gate health | Run gates rounds: per-gate and per-test seconds and verdicts | None: vendors do not run the team's gates |
| Plan churn and process friction | Plan revisions, improvement observations | None: no plan exists in vendor data |

**Inference, a hypothesis:** managers may want "how did the planned work turn out, and what did one planned unit cost" once vendor dashboards have told them usage and spend. Nothing here shows they would pay for it; open question 8 and fork 01 own that test.

**Inference:** these metrics describe runs and branches. A run-analytics record carries no actor. People enter through the PR author, the user-review author, the clarification ruling and the run-start allow-list. Fork 02 owns what that means.

## 4. What is missing, or too per-branch to roll up today

1. **No roll-up exists, by design.** **Documented** (`plugin/instructions/plan_orchestration_instructions_autonomous.md:108`): "There is **no** cross-run roll-up across parallel run copies: that is a deliberate choice, not an omission". Every record is keyed by branch alone.
2. **No repository, organisation or member key.** **Documented:** a run-analytics document holds `branch, gate_logs, rounds, run, schema, sessions`, and a session record holds no actor. **Inference:** a view across repositories takes the repository from where it read the file, and any team grouping from GitHub or from config that does not exist yet.
3. **`statistics.md` is Markdown, not data.** **Documented** (`plugin/agents/statistics-plan-writer.md:137-147`): it is a fixed Markdown template. **Inference:** a reader has to parse values out of the bullets, and any wording change to `plugin/samples/sample_statistics.md` breaks it.
4. **"100%" means two things.** **Documented** (`plugin/agents/statistics-plan-writer.md:52`): with no review file the rate is 100%, with status `pre-user-review`. **Documented, from `harness-runs/`:**
   - 153 of 180 files are `pre-user-review`, all at 100%;
   - 28 branches have a review file, and 27 of those are `post-user-review`.

   **Inference:** an average over all branches would read close to 100% and mean little. A manager view has to show what share of branches were reviewed next to the rate.
5. **The review cost depends on how the reviewer writes.** **Documented** (`plugin/agents/statistics-plan-writer.md:110-122`): observations are counted by whatever enumeration the file uses, and default to Minor. **Inference:** this is fine for one branch and weak for comparing teams.
6. **Schema drift.** **Documented** (`scripts/run-analytics.sh:84-103`): four schema versions coexist, and older records lack token figures.
7. **Cost has two meanings.** **Inference:** `total_cost_usd` is an API-rate estimate whichever credential paid, and the records do not name the credential.
8. **Stalls, failure reasons and open parks are not committed.** **Documented:** park files and the registry are gitignored, and the stall restart count lives in the bundle, which expires (§2). **Inference:** a manager view can count resolved parks after the fact. It cannot count stalls, failure reasons or wait time unless a committed record carries them. Labels are current state only, so history has to come from lifecycle comments or Actions runs.
9. **Local runs leave nothing on GitHub.** **Documented** (`docs/github-run-control.md:367`): "A locally executed run gets none" of the comments and labels.
10. **Where the files live after merge depends on the adopter.** **Documented:** here the tree is on `dev` (181 `branch_statistics` paths) and absent from `main` (0 `harness-runs/` paths). **Inference:** the view needs a config key naming the branch it reads.
11. **#494 is unbuilt.** **Inference:** it is the natural source of "what is waiting on people", and it should be written as data.

**Inference, the smallest enabling change:** add one committed, versioned JSON record per branch (or #494's run summary in JSON) carrying:
- repository and branch, engine, start and end, and final state;
- the success rate, its inputs, and whether a review happened;
- park count and wait time, stall restarts and failure reason;
- cost, and the credential type that paid it.

The fold across repositories can stay in Studio. That keeps the line `docs/paid-team-layer-research.md:208` draws: per-branch analytics free, combined analytics paid.

## 5. What Studio already plans to show

- **Documented** (`firu-daniel/devscenestudio` issue #1):
  - Done cards "show run time, tokens, cost, cache hit rate and success rate, taken from the committed run analytics and branch statistics" (item 13);
  - the data layer reads labels, progress comments, the `harness-state` artifact, PRs and the committed analytics (item 5);
  - one repository at a time, and "Changing the repo refreshes all three columns" (item 8).

  `research/product-startup-research/05-harness-integration.md:163` puts `analytics` in `RunDetail`.
- **Inference:** Studio as planned is a board for one repository and one run at a time. It has no view across repositories, no trends, no team grouping and no aggregates. A manager edition would add exactly those over the same reads, so it extends Studio's data layer rather than adding a second one.

## 6. What this means for the manager edition

- **Inference:** do not rebuild vendor analytics. Adoption, spend, per-user activity and, for Copilot and Devin users, agent PR merge outcomes are already in dashboards the buyer has.
- **Inference:** the candidate product is narrower. It ties agent work to a **plan**: size set before the work, human review cost per planned unit, parks and waits, the team's own gates, the harness's review chain, and cost per planned point. It also works across repositories, which Studio does not plan.
- **Inference:** an optional join with vendor data, read with the manager's own admin key, could reconcile estimated run cost with billed spend. That is a read of reporting endpoints, not a change to how Claude is called. **Unverified** whether Anthropic's terms allow a third-party tool to redisplay Admin API data. The docs encourage "executive dashboards".
- **Inference:** a view that groups by repository and run, rather than by a per-user leaderboard as the vendors do, is easier to defend in the EU. Fork 02 decides.
- **Inference:** the records are not ready for a roll-up (§4). A small change in the free core comes first.

## Open questions

1. Do Anthropic's terms allow a third-party desktop app to fetch and redisplay Admin or Enterprise Analytics API data with the customer's own key? **Who:** Anthropic. This question has to be **added** to the drafted email in `devscenestudio/research/product-startup-research/09-anthropic-terms-licensing.md` → `## Draft email to Anthropic`, whose items (a)–(f) do not cover it.
2. Can organisation owners see the Copilot dashboard itself, or only the API reports? **Who:** a test on a Copilot Business organisation, or GitHub support.
3. What do the Codex Analytics API and dashboard return, and on which plans? **Who:** a logged-in read of `chatgpt.com/public/admin/api-reference`, or OpenAI sales.
4. How does Devin assign a session's size, and do other agent products (Amazon Q / Kiro, Gemini Code Assist / Jules, Factory) report outcome by task size? **Who:** Cognition's docs or sales; a follow-up search.
5. Which branch should a manager view read: the run branch, the integration branch or the default branch? **Who:** the maintainer, through a harness config key.
6. Should `statistics.md` get a JSON twin, and should #494 be JSON-first? **Who:** the maintainer, when planning #494.
7. Would managers trust a success rate that depends on how the reviewer writes, or would they rather see raw findings and parks? **Who:** a test with two or three adopting companies.
8. Do managers who already pay for Claude Team, Copilot Business or Devin want a second dashboard for plan-tied metrics at all? **Who:** interviews with leads; fork 01.

## Fork verdict

The vendors already give managers adoption, activity, attribution and spend per user and per day, on plans those managers already pay for, so a manager edition must not sell those. Some vendors also measure agent outcomes in part. Copilot reports agent PRs merged, time to merge and merged PRs with no later human change request. Claude Code Review reports findings by severity per repository and per PR. Devin reports merged PRs by session size and cost per session. What remains DevScene's alone is narrower: agent work tied to a plan sized before the work, the severity-weighted cost of human review on that plan, parks and waits, the team's own gates, the harness's pre-PR review chain, and cost per planned point and phase, across repositories. The records to produce this exist, and a one-loop join shows the roll-up is mechanically possible. But they are per branch by design, carry no repository or team key, mix Markdown with four JSON schemas, report 100% for unreviewed branches, and lose stalls and failure reasons. A small free-core change, a committed per-branch JSON record, comes before any paid view. Confidence is high on the vendor facts, except Codex, which is partly Unverified, and medium-low that the narrower plan-tied metrics are what managers would pay for, because no buyer was asked.

## Review response

| Finding | Outcome |
|---|---|
| Must Fix 1: "none of them" measures agent outcomes | **Applied.** Verified and added Copilot's repository fields and their documented shares, the Claude Code Review dashboard (`code-review-costs` → `## View usage`) and Devin's `/v3/enterprise/metrics/sessions` to the §1 table and new subsections. The claim is narrowed in §1's closing subsection, in §3 (column renamed to "Nearest vendor signal, and the gap"), in §6 and in the verdict, to plan-tied metrics: size set before the work, weighted human review cost, parks, own gates, the pre-PR review chain, and cost per planned point and phase |
| Should Fix 1: acquisition citation | **Applied.** Now cites Cursor's own post (https://cursor.com/en-US/blog/joining-spacex, 2026-08-14). That post's banner, "Cursor is now Grok Build", is Documented, so the Unverified label on product identity is dropped. The leftover Unverified items are the AI Code Tracking API and the price |
| Should Fix 2: open question 1 and the email | **Applied.** Question 1 now says the question has to be added to the 09 draft email, whose items (a)–(f) do not cover it (verified at `09-anthropic-terms-licensing.md:261`) |
| Should Fix 3: demand claim stated as fact | **Applied.** Rephrased as a hypothesis pointing to open question 8 and fork 01 |
| Should Fix 4: Cursor visibility | **Applied.** "Members see their own data, and others on the Usage Leaderboard" |
| Should Fix 5: Copilot organisation-dashboard quote | **Applied.** Quotes the changelog sentence and its enterprise-only access path; Unverified kept |
| Nice 1: length | **Applied in part.** Cut from about 5,060 to about 4,670 words by `wc`, this section and the new vendor rows included. §2's table and §4 merged rows; §5 is down to two bullets |
| Nice 2: OpenTelemetry access | **Applied.** The table row notes developers can set it in their shell or `~/.claude/settings.json` |
| Nice 3: other comparators | **Applied in part.** The method section says Amazon Q / Kiro, Gemini Code Assist / Jules and Factory were not searched; open question 4 carries them |
