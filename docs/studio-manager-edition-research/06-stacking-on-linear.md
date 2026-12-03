# Studio manager edition research — stacking on Linear

**Who reads this:** the maintainer, deciding how a paid manager edition of DevScene Studio would sit beside Linear, and the session that merges forks 05 and 06 into `README.md`. **It owns:** the fit. Which engineering-intelligence vendors read Linear and what they take; paid add-ons on Linear's API and what Linear later built itself; where DevScene and Linear could meet (trigger, write-back, estimates against story points); where a manager view would live, and what that does to options A–E, pricing units, the EU design rules and hosting; and whether Linear weakens the plan-tied differentiator. **It does not own:** Linear's plans, prices, gates, API terms and customer profile (fork 05); the vendor market (`01`); vendor dashboards for agents (`03`); Studio's form and licence (`04`).

## How this was researched

Supervised session, pages retrieved on **2026-12-03** with web search and page fetches. Linear's own pages came first (integrations directory, developer docs via `linear.app/llms.txt`, changelog), vendor pages next. Search-result text alone is marked Unverified.

Repository reading, read-only: `docs/github-issue-trigger.md`, `docs/github-run-control.md`, `docs/remote-execution.md`, `docs/watcher.md`, `docs/paid-team-layer-research.md` (PTL), `docs/scene-integration-layer-research/` (SIL), `plugin/agents/statistics-plan-writer.md`, `plugin/agents/task-plan-writer.md`, `cli/templates/scripts/lib/harness-run-lib.sh`; Studio's README, `research/` and `src/`.

**Linear in this repository.** `grep -rniw linear` over `scripts/`, `cli/src/`, `cli/templates/` and `plugin/` returns nothing; Studio's `src/` and `README.md` have none. Linear appears only in research: as a pricing comparator and an unbuilt integration (SIL `README.md:111,114-115`, `06-suite-as-built.md:78,124-129,194-198`), and as a paid line (SIL `03-open-core-precedents.md:224`; `12-revenue-odds.md:52`, route **R5 "Paid connectors (Jira, Linear, Slack) sold alone"**). **Documented: DevScene and Studio have no Linear integration.**

Statement kinds as in `_linear_brief.md`: **Documented**, **Inference**, **Unverified**; **Lawyer** for a lawyer. Not legal advice.

**Pages that failed.** `linear.app/docs/coding-sessions` (404); `linear.app/docs/estimates.md` ("Not Found", so estimate facts come from search excerpts); `linear.app/docs/github-integration.md` (a heading-only stub; the reviewer fetched `linear.app/docs/github`, cited below). LinearB's docs index has no Linear article. Searches pairing Haystack, Axify, Faros or Multitudes with Linear found nothing.

---

## 1. Engineering-intelligence vendors that read Linear

| Vendor | What it takes from Linear | How | Source (Documented unless marked) |
|---|---|---|---|
| **Swarmia** | Issues and projects per team, statuses mapped, cycles shown as sprints | Linear admin auth, then webhooks | [help.swarmia.com](https://help.swarmia.com/getting-started/integrations/linear) |
| **Jellyfish** (since 2025-11-12) | Issue, project and comment events; work allocation, DORA, delivery forecasts, AI Impact. Also a **Jellyfish Agent** in the directory that collects developer-experience feedback; no price published | Webhooks | [listing](https://linear.app/integrations/jellyfish), [blog](https://jellyfish.co/blog/linear-integration/), [agents directory](https://linear.app/integrations/agents) |
| **DX (Atlassian)** | Teams, projects, labels, states, issues, users; cycle time | Service account's API key | [docs.getdx.com](https://docs.getdx.com/connectors/linear/) |
| **Span** | Initiatives, issues, projects, milestones, users | Admin's API key | [listing](https://linear.app/integrations/span) |
| **minware** | Cycle time, WIP, sprint completion, and "visibility into **agent sessions, token spend**", AI impact, cost allocation, "token spend by cycle or project" | GraphQL API | [listing](https://linear.app/integrations/minware) |
| **Larridin** | As a **Linear agent** (`@larridin`): issue-to-production traces, cycle and project scores, agent completion rates, **cost per issue**, "per team and per developer" signals | Read-only OAuth or keys to Linear, GitHub, Claude Code, Codex, Cursor and others | [listing](https://linear.app/integrations/larridin). "From $25,000 a year", **Unverified** (search text of Larridin's comparison pages; a competitor says $50,000+) |
| LinearB; Haystack, Axify, Faros, Multitudes | No evidence found | — | LinearB docs index; two searches |

**None is sold as a Linear add-on.** Each listing points to the vendor's own pricing; none shows Linear billing (Documented absence on the pages fetched). The directory is discovery, not a sales channel (`05 → §1`).

**Inference.** Linear is a standard data source for the category. Two vendors, minware and Larridin, already measure **agent work over Linear** (sessions, token spend, cost per issue), and Larridin does it from inside Linear. None reads a DevScene plan, review cost or park (`01 → §5`).

---

## 2. Paid add-ons in Linear's ecosystem, and what Linear absorbed

| Add-on | What | Price | Traction | Source |
|---|---|---|---|---|
| **Screenful** | Charts, reports, cycle/lead/reaction time, scheduled reports; read-only | Starter $29, Pro $59, Scale $129, Enterprise $399 a month; two months free yearly; unlimited users; priced by **data sources** (6 / 15 / 60 / 200), each Linear team one source | None published | [screenful.com/pricing](https://screenful.com/pricing), [guide](https://screenful.com/guide/linear), Documented |
| **Everhour** | Time tracking, estimates, budgets on Linear issues | $8.50 a seat a month yearly, minimum 5; Linear on paid plans only | "Thousands of teams", Asana marketplace, not Linear-specific | [everhour.com/pricing](https://everhour.com/pricing), Documented |
| **Cyrus** | Open-source Claude Code runner as a Linear agent; bring your own Claude billing | Community free (self-hosted); Pro $50, Team $120 a month; Enterprise custom | One testimonial | [atcyrus.com/pricing](https://www.atcyrus.com/pricing), Documented |
| **Larridin** | §1 | §1 | None published | §1 |

**What Linear built itself** (Documented): **Insights**, public beta 2023-03-23 on the then Plus plan ([changelog](https://linear.app/changelog/2023-03-23-linear-insights)), burn-up charts 2023-06-15 ([changelog](https://linear.app/changelog/2023-06-15-burn-up-charts)), now Business and Enterprise ([docs](https://linear.app/docs/insights.md)); **Dashboards**, 2025-07-24 ([changelog](https://linear.app/changelog/2025-07-24-dashboards)), Enterprise only (`05 → §2`); **its own coding agent**, 2026-06-11, "using Claude Code and Codex" ([changelog](https://linear.app/changelog/2026-06-11-coding-sessions)), turning issues into draft PRs ([docs](https://linear.app/docs/linear-cloud-coding-agent.md)), after partner agents Cursor (2025-08-21) and Codex (2025-12-04).

**Inference.** Linear absorbs reporting and agent layers once they prove common; time tracking it leaves to others. No add-on publishes revenue or Linear user counts (searched Screenful, Everhour, "analytics for Linear"). An add-on selling reports on Linear's own data is what Linear absorbs; one selling data Linear cannot see is safer.

**SIL route R5 (paid connectors).** §3's trigger and write-back are that connector. Inference: this fork makes R5 weaker alone. Free agent runners (Cyrus Community) and vendor agents already connect Linear to coding agents, and Linear absorbs common layers. A Linear connector fits better as free core for adoption, or as one more reason inside a team tier (as `12 → R5` already allows), than as a product on its own. R5's own test, whether two prospects name the same tracker, still stands.

---

## 3. DevScene and Linear: the surfaces

### 3.1 How runs start today

A GitHub label, checked against the labeller's write access and `DEVSCENE_RUN_ACTORS` (`docs/github-issue-trigger.md → ## 1.`, `## 3.`); a `repository_dispatch` of type `harness-task`, for "any tracker that can send an HTTP request", with Jira's **Send web request** as the untested example (`## 6.`); and the local inbox, which the watcher polls with "no queue server, no webhook and no scheduler" (`docs/watcher.md → ## 1.`). All Documented. Adapters for other forges "stay open" (`docs/remote-execution.md → ## 5.`).

### 3.2 What a Linear trigger would look like

| Route | Hosting | Fit |
|---|---|---|
| **a. Linear → GitHub Issues sync → the existing label trigger** | None | Linear's GitHub Issues sync carries labels; two-way sync covers "one repo … at a time"; actions map to a user who connected a personal GitHub account ([linear.app/docs/github](https://linear.app/docs/github), Documented). Inference: workable for one repository. Without a connected account the GitHub actor is not stated; if it is a bot, the trigger refuses it unless it is listed in `DEVSCENE_TRIGGER_ALLOWED_BOTS`, and the bot then vouches for text anyone in Linear wrote (`github-issue-trigger.md → ## 4.`) |
| **b. Linear webhook → `repository_dispatch`** | A relay | Linear's webhook headers are fixed and its body is the entity's GraphQL shape ([developers/webhooks](https://linear.app/developers/webhooks), search text). It cannot carry GitHub's `Authorization` header, so it needs a relay, as GitLab does |
| **c. Scheduled poll** | None | A scheduled Actions workflow or the watcher's poll pass reads labelled issues through Linear's API and calls `remote-run.sh start` or drops into the inbox. Inference: the cheapest real trigger; minutes of latency; Linear users must be mapped to `DEVSCENE_RUN_ACTORS` |
| **d. A DevScene Linear agent app** | **Always-on public endpoint** | Installed by an admin with `actor=app`; delegation or mention sends an `AgentSessionEvent` webhook. The receiver must answer within **5 s** and the agent must act within **10 s** ([developers/agents](https://linear.app/developers/agents), [agent-interaction](https://linear.app/developers/agent-interaction), Documented). Agents are not billed seats ([agents-in-linear](https://linear.app/docs/agents-in-linear.md)) |

**How others meet the 5 s rule (answering `05` OQ7 as far as found).** Codex, Cursor, Copilot (GA 2026-07-23, [GitHub](https://github.blog/changelog/2026-07-23-copilot-cloud-agent-for-linear-is-now-generally-available/)), Devin and Factory receive delegations on their own clouds (Documented from their listings). Cyrus documents self-hosting behind a Cloudflare Tunnel, ngrok or a VPS, and Hookdeck publishes a relay guide for it ([hookdeck.com](https://hookdeck.com/webhooks/platforms/how-to-run-claude-code-as-a-linear-agent-with-cyrus-and-hookdeck-cli), Documented). Merlin says only that a teammate must have its desktop app or CLI running ([listing](https://linear.app/integrations/merlin)). That Merlin, Comma and Kadmo put a vendor-hosted relay in front is **Inference**: nothing found shows a desktop receiving Linear webhooks directly.

**Inference.** Route d is how the market works, and it needs hosting. Route c gives most of the value with none. In the assignee menu DevScene would meet Linear's own agent, Copilot, Codex and Cursor, all free to install. A relay calls no Claude model; the run still does, on the adopter's credential (`docs/remote-execution.md → ## 9.`). Whether a maintainer-run relay starting runs on adopters' subscription tokens counts as "routing other people's usage" is **Unverified** (open question 3).

### 3.3 Where results could be written back

- **Comments** on the Linear issue for the lifecycle events of `github-run-control.md → ## 5.`; an API key, no hosting.
- **Agent activities** (route d only): `elicitation` for a park's question, `response`, `error`, a session `plan` (technology preview) mirroring the four progress phases, `externalUrls` for the PR (Documented, agent-interaction).
- **PR link.** Linear links a PR whose branch name, title, commit message or description (with a magic word such as `Fixes ENG-123`) carries the issue ID ([linear.app/docs/github](https://linear.app/docs/github), Documented; hyphenated examples only). DevScene's branch names are an `[a-z0-9_]` title fold (`harness-run-lib.sh:3921-3930`) and the PR body says only `Started from #<n>.` (`github-run-control.md → ## 4.`). Inference: putting the ID in the PR title or body is a small change.

**Inference.** Lifecycle state, the PR link and park questions fit Linear well. **Per-branch success rate should not go into Linear issue fields, estimates or labels.** Insights slices issue measures by any property, its example being "Issue count by Assignee" ([docs](https://linear.app/docs/insights.md), Documented). After delegation the human assignee stays, since delegating sets `delegate`, not `assignee` (`05 → §4.1`). A success rate stored on the issue would become a per-person chart outside DevScene's policy lock (`README.md → §3`, rules 1 and 4). Comment and reply text is not an Insights measure, so this risk is specific to fields and labels.

### 3.4 Linear estimates against DevScene story points

| | Linear estimate | DevScene story points |
|---|---|---|
| Who, when | A person, on the issue, before the work; **opt-in per team** (Team Settings → General → Estimates), else Linear counts "1 estimate point per issue" (estimates docs, search excerpt, Unverified) | `task-plan-writer`, after the run starts |
| Unit | One value per issue; scales top out at 64 (exponential), 21 (Fibonacci), 7 (linear), T-shirt mapped to Fibonacci (search excerpt, Unverified) | 20 / 10 / 5 per task, uncapped sum (`task-plan-writer.md:111`, Documented) |
| Size | Single digits to 64 | ≈147 per branch, from this repository's own self-adopted runs (`03 → §2`); an adopter's may differ |
| Used for | Insights "Effort" | Success-rate denominator (`statistics-plan-writer.md:70-94`) |

**Inference.**
- One-to-one mapping fails: different scale, author and time. Writing DevScene's total into the estimate field would break the scale and overwrite the team's estimate.
- They are useful side by side. Today the planner grades its own size, a **denominator** trust problem that the earlier round did not state; its stated trust problems (`03 → §4` item 5, `README.md → §7` risk 4) concern the numerator. A team's own estimate, where one exists, is an outside check on that size. Held per team over time, the ratio is a calibration.
- **For the merge:** `05 → §3` calls Effort "the same quantity DevScene's success rate uses as its denominator". This fork disagrees. Both are summed estimates, but the scales, authors and timing differ, so they are not the same quantity.

---

## 4. The manager view on top of Linear

### 4.1 What Linear already gives the manager

`agents-in-linear` says Insights can be "sliced or segmented by **Delegate**" to measure work handled by agents (Documented). The Insights page itself does not list Delegate, so the slice is **untested** (`05 → §4.4`, `05` OQ4). Insights measures issue count, Effort, cycle, lead and triage time on Business and up. Spend on Linear's own agent is under Settings → Usage & limits. **Inference.** For teams that estimate and delegate, Linear may already answer "how much work went to agents, how big by our estimate, how fast". It sets no estimate against an outcome (`05 → §3`), and nothing inside the run is visible to it.

### 4.2 Three forms, against options A–E

**i. Studio manager app reading GitHub + Linear** (option **A**, also C). The app reads Linear with the manager's own key and joins runs to Linear teams, projects and estimates. It needs no hosting and keeps rule 5 (no vendor data path). Two gaps:
- **No join key today.** No run record carries a Linear issue ID. The trigger takes a GitHub issue or a dispatch, and the PR body names only `#<n>`. The join needs a free-core change: a Linear ID in the task prompt's provenance and in the per-branch JSON record that `README.md → §8` step 1 already puts first. Then Linear supplies the team key the records lack (`03 → §4` item 2).
- **Admin and terms.** Third-party app management is Basic and up, so the manager may need an admin's leave (`05 → §2`). Linear's terms bar using the Service to build "products or services competitive to the Service" (§2.2(g)) and let Linear "cease providing the API at any time" (§2.3). Fork 05 reads this as platform risk and a **Lawyer** point, not a bar (`05 → §5`). It bites less on an app whose core data is GitHub's.

**ii. Inside Linear: option F, a Linear agent app.** `@devscene` replies with team-level reports, as Larridin's agent does, or scheduled project updates. It is the **only Linear-native shape the market has tested** (Larridin). An app reply is not an Insights field, so the app itself can apply *k*, team units and the policy file before it writes. Its real weaknesses are three:
- **Hosting**: the always-on 5-second endpoint (§3.2 d).
- **Rule 5**: a maintainer-hosted app routes Linear and run data through the vendor's server, unless each adopter hosts it.
- **Terms**: an analytics app living inside Linear beside Insights and Dashboards is where §2.2(g) and §2.3 bite hardest (`05 → §5`, **Lawyer**).

Two residual EU points: replies are readable by the whole workspace, and any field or label write-back falls under §3.3's warning. A templated or model-phrased team summary does not breach rule 12, which forbids model evaluation of **people**. Scheduled project updates from a GitHub Action are free core if free; only a paid writer inside the CLI would be option E, which the brief rules out.

**iii. A record fed to vendors' Linear-aware dashboards.** DevScene writes run state and PR links to Linear issues, and Swarmia, Jellyfish, DX, Span or minware pick them up. This is free core and makes DevScene a **data source** (`01` OQ5). It needs no hosting. The vendors' own rules then apply, and Larridin's per-developer view shows the risk.

**Inference.** A stays first: it needs no hosting, keeps rule 5 and carries the least terms exposure. F is a real second shape if hosting is accepted under SIL's weighing and a lawyer clears §2.2(g), and an adopter-hosted relay keeps rule 5.

### 4.3 Pricing units

Linear bills per member and not for agents (§3.2); vendors bill per tracked developer with viewers free (`01 → §6`); Everhour bills per seat; Screenful per data source, with a Linear team as one source (§2). **Inference.** "Linear teams covered" is a published, non-personal unit that fits the edition's team-level design and `README.md → §5`'s organisation bands. Nothing shows a manager pays more because Linear is present.

### 4.4 Hosting

Forms i and iii, the polling trigger and API-key write-back need none. Only an agent app needs an always-on endpoint. Three ways to run it: on the maintainer's server (hosting plus a vendor data path); on the adopter's own Cloudflare Worker or tunnel (Cyrus Community); or through an adopter-paid relay service such as Hookdeck, with no server of their own (Inference from Cyrus's and Hookdeck's guides).

---

## 5. The plan-tied differentiator

- **Weaker, only for Linear teams that estimate.** For them, Linear ties delegated work to a human size set before the work (§4.1, the Delegate slice untested). minware and Larridin sell agent sessions, token spend and cost per issue over Linear (§1). Teams without estimates get "1 point per issue", which is no plan.
- **Held.** A per-issue estimate is not a plan: no task breakdown, no review cost, no rate (`05 → §3`). No one found sees severity-weighted review cost, parks, gate rounds, the harness's review chain or cost per planned point by phase (`03 → §3`).
- **Possibly stronger in credibility**, from the estimate as a denominator check (§3.4).

**So: narrower, not redundant** (Inference). For Linear teams the pitch becomes "what happened inside agent runs, against the plan you set in Linear".

---

## Review response

| Finding | What was done |
|---|---|
| MF1 option F's case rested on an overstated EU argument | §4.2 ii rewritten. Field and label write-back, which Insights slices by person, is kept apart from app replies, which the app can keep team-level. The rule 12 claim is corrected. F is weighed on hosting, rule 5 and §2.2(g)/§2.3 (`05 → §5`), and named as the only market-tested Linear-native shape. A stays first on those grounds. Verdict restated |
| SF1 differentiator caveats | Estimates opt-in and the "1 point" default; the Delegate slice marked untested; "no estimate against outcome" cited. §5 and the verdict say "only for teams that estimate" |
| SF2 join key and terms for form i | No-join-key gap tied to the free-core record; terms cited from `05 → §5`; old OQ5 closed |
| SF3 Screenful prices | Replaced from `screenful.com/pricing`, Documented; unit named as data sources |
| SF4 label sync and PR linking | Route a updated from `linear.app/docs/github`; OQ1 narrowed; PR-linking ways listed |
| SF5 Merlin, Comma, Kadmo relay claim | Relabelled Inference; only Cyrus and Hookdeck Documented; answers `05` OQ7 |
| SF6 missed Linear mentions and R5 | Method corrected; R5 paragraph added to §2 |
| SF7 miscited trust problem | Restated as a new denominator point (Inference) |
| SF8 minware agent sessions | Added to §1, the inference and §5 |
| NtH1 Jellyfish | "Cycle and lead time" dropped; Jellyfish Agent named, no price (answers `05` OQ8 in part) |
| NtH2 Insights citations | Burn-up cited to its entry; Dashboards Enterprise-only; "draft PRs" cited to the docs |
| NtH3 tension with 05 | Noted in §3.4 for the merge |
| NtH4 admins gate form i | Added |
| NtH5 third relay route | Added to §4.4 |
| NtH6 "E-like" sentence | Clarified: free if free |
| NtH7 ≈147 caveat | Added |
| NtH8 length | In part. The §3.2 cells and §2 were trimmed, but the content the review asked for was added. The file is about 3,500 words including this table, still over 3,000 |

## Open questions

1. Without a connected personal GitHub account, which actor applies a label synced from Linear? It decides route a. **Who:** a test on the standing test repository.
2. Can Linear Automations send an arbitrary web request with custom headers, as Jira's rule can? If so, `repository_dispatch` needs no relay. **Who:** a test workspace.
3. Does a maintainer-run trigger relay, starting runs on adopters' subscription tokens, fall under Anthropic's rule against routing others' usage? **Who:** Anthropic; add it to the drafted email (`README.md → §9` OQ6).
4. Does Linear's PR linking match an underscore branch name (`eng_123_…`)? **Who:** a test.
5. Is a team-level analytics agent inside Linear "competitive to the Service" under §2.2(g)? **Who:** **Lawyer**; Linear developer relations (`05` OQ1).
6. What do Larridin, minware and Screenful earn, and does any team pay for one on top of Linear? **Who:** the vendors; buyer interviews.
7. Would a lead on Linear Business, with delegated work in Insights, pay for the in-run view? **Who:** the priced test of `README.md → §8` step 3, asked of Linear teams.

## Fork verdict

Linear is mainly a **surface and a data source**, partly a **competitor**, and discovery rather than a sales channel. Swarmia, Jellyfish, DX, Span and minware read it. minware and Larridin already sell agent sessions, spend and cost per issue over Linear. Linear itself absorbed reporting (2023, 2025) and a Claude Code–based coding agent (2026), which makes a paid Linear connector (SIL R5) weak alone. For teams that estimate, Linear narrows the "sized before the work" half of the differentiator. The in-run half stands: review cost, parks, gates and cost per point. DevScene has no Linear integration. Polling and API-key write-back need no hosting, while an agent app needs an always-on endpoint. Option A stays first: the app adds a Linear read, given a Linear ID in the free-core record, and needs no hosting, keeps rule 5 and carries the least terms risk. A Linear agent app (F) is the market-tested second shape, open if hosting and §2.2(g) are cleared. Confidence: high on documented facts, medium on fit inferences, low on any revenue effect.
