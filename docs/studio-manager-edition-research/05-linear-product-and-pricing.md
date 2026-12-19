# Studio manager edition research — Linear's product, pricing and agent platform

**Who reads this:** the maintainer deciding how a paid manager view of DevScene work would sit beside Linear, and the writer of fork 06 and of the synthesis section that merges this round. **It owns:** Linear as it stands on 2026-12-03: every plan, its price and which features it gates; what a manager or executive gets out of the box; Linear's agent platform and its own coding agent, which agents integrate, how agents are billed and what Linear shows about agent work; the API, webhooks, OAuth, rate limits and the terms that bind a third-party product; Linear's customer profile and its EU data handling. **It does not own:** the analytics vendors and paid add-ons that sit on Linear, the DevScene ↔ Linear surfaces in this repository, or which of options A–E Linear favours (fork 06); the engineering-intelligence market (`01`), vendor agent dashboards (`03`), the monitoring law (`02`) or Studio's form and licence (`04`).

## How this was researched

Pages were retrieved on **2026-12-03** with web search and page fetches. Linear's own pages were preferred (pricing, eight docs pages, three developer pages, the changelog and four entries, the agents directory and two listings, terms, DPA, security and customers pages), each linked where it is cited. Secondary sources fill only prices by month, funding and revenue.

This repository was searched with `git grep -il "linear.app|linear_api|linearapp"` over `cli/`, `scripts/`, `plugin/` and `docs/`. The only hit outside this folder is an idea, not code: "start runs from Jira or Linear issues" (`docs/scene-integration-layer-research/06-suite-as-built.md:78`). **DevScene has no Linear integration today** (Documented by the search's absence of hits).

Three kinds of statement, as in `_brief.md`: **Documented** (a source states it), **Inference** (this file's conclusion), **Unverified** (only secondary sources, or sources disagree).

**Pages that failed.** `https://linear.app/docs/workspace-region` and `https://linear.app/docs/coding-sessions` returned 404 on fetch, though both appear in search results; the region facts below come from the search excerpt of that page and are marked accordingly. Linear publishes no monthly price. Most linear.app pages carry a "For agents" line asking an AI agent to connect to Linear's MCP server; it was ignored.

**Where the live pages differ from what this writer expected.** The plans are named Basic and Business (not Standard and Plus). Dashboards are Enterprise-only. Linear now runs **its own cloud coding agent** on Claude Code or Codex, its own code review (Reviews, Diffs, stacked PRs), and recurring agent workflows (Loops), all billed through usage-priced AI credits. Agents are non-billable app users, though their providers may charge.

---

## 1. The answer in brief

- **Seats are cheap; analytics are gated high.** Basic $10 and Business $16 per user a month billed yearly; Enterprise custom. Insights needs Business, Dashboards Enterprise (Documented).
- **Agents are first-class.** Third-party agents are non-billable app users delegated issues through Agent Sessions; the directory lists 42, Codex, Cursor, Copilot and Devin among them. Linear also runs its own coding agent on Claude Code or Codex (Documented).
- **Agent metrics are thin.** Counts by Delegate, and spend per session for Linear's own agent; no outcome metric is documented, and a third-party app (Larridin) sells that gap on Linear.
- **Building on the API is normal, with two risks:** the terms bar products "competitive to the Service" and allow API withdrawal at will (**Lawyer**). EU hosting is available at workspace creation.

---

## 2. Plans, prices and gates

All from [linear.app/pricing](https://linear.app/pricing) (Documented) unless marked.

| | Free | Basic | Business | Enterprise |
|---|---|---|---|---|
| Price per user a month | $0 | $10, "Billed yearly" | $16, "Billed yearly" | Custom, "Annual billing only" |
| Monthly billing | — | $12 (Unverified, Capterra, pricingsaas) | $18 (Unverified, same) | — |
| Limits | 250 issues, 2 teams, 10 MB uploads | Unlimited issues, 5 teams | Unlimited teams; private teams; guests | All of Business |
| Issues, projects, cycles, initiatives, Pulse, Triage, Customer requests | ✔ | ✔ | ✔ | ✔ |
| Linear Agent, agent platform, MCP | ✔ | ✔ | ✔ | ✔ |
| Cloud coding agent, Automations | ✔ AI credits (see note) | ✔ AI credits | ✔ AI credits | ✔ AI credits |
| Guided Reviews ([changelog](https://linear.app/changelog)) | ✘ | ✔ since 2026-10-08 | ✔ | ✔ |
| Third-party app management | ✘ | ✔ | ✔ | ✔ |
| Triage responsibility and rules, Issue SLAs, Linear Asks | ✘ | ✘ | ✔ | ✔ |
| **Insights** | ✘ | ✘ | ✔ | ✔ |
| Triage Intelligence, Code Intelligence | ✘ | ✘ | ✔ | ✔ |
| Team initiatives ([docs](https://linear.app/docs/initiatives)) | ✘ | ✘ | ✔ | ✔ |
| **Dashboards**, sub-initiatives, saved initiative views | ✘ | ✘ | ✘ | ✔ |
| SAML, SCIM, audit log, IP restrictions, HIPAA, uptime SLA | ✘ | ✘ | ✘ | ✔ |

- **Free and the coding agent: the sources conflict.** The pricing page now marks the cloud coding agent on Free; the [2026-06-11 launch entry](https://linear.app/changelog/2026-06-11-coding-sessions) said "Available on Basic, Business, and Enterprise plans". The pricing page is the later source, but neither says Free includes any credit balance, so a Free workspace must buy credits to use it (Inference).
- **Who is billed.** "Customers are billed for the number of unsuspended users within a workspace", in any role ([billing](https://linear.app/docs/billing-and-plans), Documented). Agents are not billed (§4.1). Whether guests are billed is not stated on the billing page.
- **Discounts.** 75% off Basic and Business for non-profits and university staff; partner-affiliated startups get up to six months of Business free (Documented, same page).
- **A recent rise** from $8 and $14 is dated 2026-10-11 by one tracker and contradicted by another ([softwares.com](https://www.softwares.com/software/linear/pricing), Unverified).
- **AI credits** ([docs](https://linear.app/docs/ai-credits), Documented). Only coding sessions and Automations draw credits; "Other Linear AI features are included in your plan". Tokens cost "provider-published rates, with no markup"; sandboxes $0.03125–$0.25 per 5 minutes; an Automation run "$0.07–$0.20". With a bring-your-own key or a linked Claude organisation the provider bills tokens, but sandbox time still uses credits. In August the changelog priced sandboxes per 20-minute block, so the unit changed within three months.

**Inference.** A 50-person team pays $9,600 a year on Business, the cheapest plan with any charts. Linear charges per member, not per developer, and puts analytics one tier up; executive dashboards sit in the sales-led tier. That leaves manager reporting gated for every team below Enterprise, the room an add-on could sell into.

---

## 3. What a manager or executive gets out of the box

| Feature | What it shows | Plan | Source |
|---|---|---|---|
| **Insights** | Issue count, Effort (sum of estimates), Cycle Time, Lead Time, Triage Time, Issue Age; bar, scatter and burn-up charts; filter and slice by any property, the example being issue count **by Assignee**; link sharing to the workspace; **CSV export** | Business+ | [Insights](https://linear.app/docs/insights), Documented |
| **Dashboards** | Insights from many teams and projects on one page as charts, tables or metric blocks; dashboard-level filters; click-through to issues; workspace dashboards exclude private teams by default | Enterprise | [Dashboards](https://linear.app/docs/dashboards), Documented |
| **Initiatives** | Projects grouped by company goal; health from the latest update (on track, at risk, off track); a completion-rate graph per project | All; team initiatives Business+; sub-initiatives Enterprise | [Initiatives](https://linear.app/docs/initiatives), Documented |
| **Pulse** | Feed of project and initiative updates; daily or weekly Inbox summaries, readable aloud | All plans, not guests | [Pulse](https://linear.app/docs/pulse), Documented |
| **Linear Agent** | Helps draft project updates; flags work "at risk or falling behind" | All plans | [changelog 2026-03-24](https://linear.app/changelog/2026-03-24-introducing-linear-agent), Documented |
| **Loops** | Recurring agent workflows on project, cycle or issue changes; update docs, post to Slack | Credits; intro credits to 31 December | [changelog 2026-09-14](https://linear.app/changelog/2026-09-14-loops-for-product-management), Documented |
| **AI credit usage explorer** | "breaks down spend by team, feature, user, or loop"; "total spend, session count, and average spend per session"; spend limits by workspace, user or loop | Admins | [changelog 2026-10-08](https://linear.app/changelog/2026-10-08-stacked-pull-requests), Documented |

**Inference.** Linear answers "how much work, how fast, is the plan on track" well. It has no notion of quality: nothing weighs what a reviewer sent back, and estimates are inputs to Effort, never set against outcomes. That is `03 → §3`'s plan-tied gap, in the tracker too. For fork 06: Effort already sums estimates, DevScene's success-rate denominator.

---

## 4. Linear and coding agents

### 4.1 The agent platform ("Linear for Agents")

- **Model.** Agents are app users "installed and managed by workspace admins". Issues are delegated "by assigning the issue to the agent"; agents can be @mentioned. Agents "cannot sign in to the app, access admin functionality, or manage users" ([agents in Linear](https://linear.app/docs/agents-in-linear), Documented).
- **Billing.** "Agents are not counted as billable seats in Linear"; building agents costs nothing ([agents in Linear](https://linear.app/docs/agents-in-linear); [developers/agents](https://linear.app/developers/agents), Documented).
- **Developer contract** ([developers/agents](https://linear.app/developers/agents), [agent interaction](https://linear.app/developers/agent-interaction), Documented). OAuth with `actor=app` and scopes `app:assignable` and `app:mentionable`, installed by an admin. A delegation creates an Agent Session and sends an `AgentSessionEvent` webhook. The receiver must answer within **5 seconds**, and the agent must emit an activity within **10 seconds** or the session is marked unresponsive. Activities are `thought`, `elicitation`, `action`, `response`, `error`; session states include `awaitingInput`, `complete` and `stale`. A session can carry `externalUrls` and a **plan** checklist (technology preview). Listing in the directory is by submission; no criteria are published.

**Inference.** An Agent Session is a close fit for a DevScene run: its plan checklist could mirror the story plan, `awaitingInput` mirrors a park, and `externalUrls` can point at the PR. But the 5- and 10-second rules need an always-up public endpoint to receive webhooks. That can be a thin relay rather than the run host, as Merlin's on-machine design suggests (§4.3), but some hosting is not optional for a delegation trigger, unlike DevScene's GitHub label trigger (fork 06 to weigh).

### 4.2 Linear's own coding agent

- **Linear Agent**, public beta from 2026-03-24, is "included on all Linear plans"; Automations and Code Intelligence are Business and Enterprise and "may move to usage-based pricing" (Documented, changelog).
- **Coding sessions**, 2026-06-11: "Linear Agent can now write code using Claude Code and Codex", in Linear's cloud, needing a GitHub connection. (Documented, [changelog](https://linear.app/changelog/2026-06-11-coding-sessions)).
- **Current state** ([docs](https://linear.app/docs/linear-cloud-coding-agent), Documented): delegate an issue to Linear Agent, get a draft PR; review it in Linear's Reviews tab; GitHub only; one repository per environment. The default model is GPT-6 Sol; admins can pick Claude Opus 5.5, Claude Fable 5, Claude Opus 5, Claude Sonnet 5 and others. Admins can link a Claude organisation billed directly by Anthropic so Claude Code usage bills there.

**Inference.** Linear now competes with DevScene's trigger-to-PR loop: assign an issue, get a draft PR reviewed where the plan lives. It lacks DevScene's process: a plan sized before work, reviewer agents, gates and parks.

### 4.3 Which agents integrate

| Agent | In the directory | Source |
|---|---|---|
| OpenAI Codex, Cursor, GitHub Copilot, Devin, Factory, Warp, Sentry (Seer) | Yes | [directory](https://linear.app/integrations/agents), Documented |
| Claude / Claude Code (Anthropic, first-party) | **No.** Claude Code reaches Linear through Linear's own agent, through Linear's MCP server, or through third-party wrappers | same; search found a December 2025 request to Anthropic to make Claude Code assignable (Unverified status) |
| Claude Code wrappers: Cyrus, Boxes.dev, Merlin, Kadmo, Comma, Tembo | Yes | same, Documented |
| Charlie | Named in Linear's agent docs, **not** in the directory today | Documented, both pages |
| Analytics in the agents directory: **Larridin**, **Jellyfish Agent** | Yes | Documented |

**Merlin** is the nearest shape to DevScene: it "runs the work on an available teammate's Claude Code or Codex" on team machines, with "the Merlin desktop app or CLI running", and reports in the Agent Session ([listing](https://linear.app/integrations/merlin), Documented). No price is shown. How it receives webhooks without a server of its own is not stated (Unverified; likely a hosted relay, Inference).

### 4.4 Does Linear show managers metrics about agent work?

- **Documented:** agent user pages "show issue activity and contributions"; custom views filtered by Delegate "monitor agent involvement"; Insights sliced by Delegate can "measure how much work is being directed to and handled by agents" ([agents in Linear](https://linear.app/docs/agents-in-linear)). The Insights page itself does not mention Delegate, so the two docs pages differ in detail.
- **Documented:** for Linear's own agent only, the usage explorer gives spend, session count and average spend per session by team, feature, user or loop; hovering a session shows tokens by model, sandbox time and cost.
- **No evidence found** of outcome metrics for agent work (merged rate, rework, review findings, cost of third-party agents). Searched: Insights, Dashboards, agent and AI-credit docs, changelog July–November 2026.
- **Documented:** Larridin, a third-party directory agent, sells exactly that gap: cost per issue, completion rates, autonomous run time, agent vs human code quality, from Linear, GitHub, Claude Code, Codex and Cursor ([listing](https://linear.app/integrations/larridin)).

**Inference.** Linear gives counts and Linear-agent spend, not outcomes. The outcome layer is open, but already being sold on Linear by a third party (fork 06 owns Larridin and its kind).

---

## 5. API, webhooks, OAuth and terms

- **API.** GraphQL, OAuth 2.0 apps, webhooks ([developers](https://linear.app/api), Documented).
- **Rate limits** ([rate limiting](https://linear.app/developers/rate-limiting), Documented): OAuth apps 5,000 requests and 2,000,000 complexity points an hour per user or app user; API keys 2,500 requests and 3,000,000 points; single queries above 10,000 points are rejected. Business doubles the limits, Enterprise multiplies them by five, and workspace-level apps using actor authorization "can also get higher limits based on the number of paid users". Webhook limits are not stated. **Inference:** a manager view reading issues for a few teams once a day stays far below these.
- **Terms** ([terms](https://linear.app/terms), effective 2026-06-09, Documented):
  - §1.2: use "for Customer's own internal business purposes and not for the benefit of any third party". This binds the customer; a third-party app runs on the customer's own authorisation, so a lead using a paid app on their own workspace is plausibly within it (Inference, **Lawyer**).
  - §2.2(c): no resale or sublicensing of the Service; §2.2(g): no using the Service to "build or support" "products or services competitive to the Service".
  - §2.3: Linear "may also suspend Customer's access to the API or cease providing the API at any time".
  - §10.2: the customer owns its User Submissions. Third-party apps are at "Customer's own risk" (§3).
  - **No separate developer or API terms** were found or referenced.
- **Inference.** Nothing found forbids analytics on, or redisplay of, a customer's own data through an app the customer authorises, and the directory lists analytics apps. The risks are §2.2(g), since Linear sells Insights and Dashboards, and §2.3's at-will withdrawal: platform risk, not a bar, and **Lawyer** points.

---

## 6. Customer profile and EU data handling

- **Customers.** "Powering more than 50,000 organizations", from startups to "Fortune 20 companies"; named customers include OpenAI ("scaled to 3,000 users"), Ramp, Cursor, Figma, Monzo, Zalando and Remote ("1,000 person team"). It claims "50%" of issues "authored by agents" ([customers](https://linear.app/customers), Documented as Linear's claims). SaaStr reports Linear saying agents went from about 3% to 50% of created work in a year and are installed in 95% of paid workspaces ([SaaStr](https://www.saastr.com/50-of-the-work-created-in-linear-is-now-created-by-agents-a-year-ago-it-was-3/), Unverified: secondary, date unclear).
- **Funding and revenue.** "an $82M Series C at a $1.25B valuation", "both primary and secondary"; "Linear operates profitably"; "Over 15,000 companies" ([Linear, 2025-06-10](https://linear.app/now/building-our-way), Documented). A $2.5B valuation from an August 2026 secondary and about $100M revenue in 2025 (aggregators Latka, multiples.vc; Unverified). About 193 employees in July 2026 (aggregator; Unverified).
- **EU hosting.** Linear lets customers "store your data in the European Union or the United States when creating a Linear workspace" ([security](https://linear.app/security), Documented). The region is fixed at creation; most data, "including issue descriptions and uploaded attachments", stays in it, but notification emails, usage data and "workspace data and user account information used for analytical purposes" are stored in the US (search excerpt of [workspace region](https://linear.app/docs/workspace-region); the page returned 404 on fetch, so Unverified).
- **DPA** ([dpa](https://linear.app/dpa), Documented): with Linear Orbit, Inc., Delaware; Linear is a processor, but an independent controller for account and usage data (§8); EU SCCs (2021/914) under Irish law, plus the UK addendum; "primary processing operations take place in the United States" (§5.1). Sub-processors include Anthropic and OpenAI. Its two dates conflict (2026-11-17 and 2025-05-31). Certifications: SOC 2 Type II, ISO/IEC 27001:2022, HIPAA BAA on request (security page).

**Inference on the EU design rules (`README.md → §3`).** Linear breaks the spirit of rule 1 by default: Insights slices by Assignee and exports CSV on Business, so a manager already has per-person charts. A DevScene view that reads Linear adds Linear's assignee and estimate data to run records and makes the drill-down to people easier, not harder; the k-minimum and locked drill-down then matter more. Delegation does not lift this: assigning an agent "sets the `delegate` field, not `assignee`, so humans keep ownership" ([developers/agents](https://linear.app/developers/agents)). The delegate field allows a team-level count of agent work, but every delegated issue keeps a named human owner, so a view joining sessions to issues gets a person on each one unless it drops the assignee deliberately. Rule 1 and the k-minimum still bind. A new purpose still needs its own works-council agreement (`02 → §1`). A local app reading Linear with the manager's token adds no processor; a laptop outside the EU is a **Lawyer** point.

---

## 7. What this means for the manager edition

All Inference.

| Role | Verdict |
|---|---|
| **Competitor** | Partly. Linear gives leads throughput, cycle time, plan health and Linear-agent spend, priced in their seats. It does not give review-weighted quality, gates, parks or cost per planned point. Its own coding agent competes with DevScene's free core, not with the paid edition. |
| **Surface** | Strong. Agent Sessions fit runs, delegation fits a trigger, plans fit story plans; agents are already common in Linear workspaces (§6, Unverified share). It needs an always-on webhook relay. |
| **Data source** | Useful. Estimates, cycles, projects and initiatives give the plan context DevScene lacks across repositories; rate limits are generous. |
| **Distribution channel** | Weak but real. The directory is free to list in and holds 42 agents and analytics apps, but shows no prices and has no store or billing. Discovery, not selling. |

Managers pay $10–16 per member a month for the tracker and an Enterprise contract for dashboards. A plan-tied quality add-on for Business-plan teams sits in a gap Linear leaves. Whether buyers compare its price with Linear's $10–16 seat or with `01 → §2.1`'s $29–59 is open: `01`'s vendors charge the higher range to teams that also pay for Linear, and the Linear-native analytics apps publish no price. No evidence was found either way (open question 8).

---

## Review response

| Finding | What was done |
|---|---|
| SF1: delegate is not assignee | **Applied.** §6's EU inference now quotes `developers/agents`: delegation sets `delegate`, humans keep ownership. Team-level agent counts are possible, but every delegated issue keeps a named owner, so rule 1 and the k-minimum still bind |
| SF2: price anchor stated as fact | **Applied.** §7 now says the anchor is open, with the evidence on both sides; open question 8 asks it. §2's "well under $29–59" clause removed |
| SF3: Free-plan coding agent conflict | **Applied.** §2 table flags it, and a new bullet sets the pricing page against the 2026-06-11 launch entry |
| NtH1: Guided Reviews gate | **Applied, corrected.** Added to §2's table. The 2026-07-30 entry said Business and Enterprise; a 2026-10-08 entry, "Guided Reviews on Basic", added Basic |
| NtH2: agents are not free | **Applied.** Method note says providers may charge |
| NtH3: agent prevalence | **Applied** in §6 and §7, marked Unverified |
| NtH4: actor-authorization limits | **Applied** in §5 |
| NtH5: relay, not run host | **Applied** in §4.1, §7 and the verdict |
| NtH6: length | **Applied.** §1 cut to four bullets |
| NtH7: primary funding source | **Applied.** Linear's own 2025-06-10 post now Documents the Series C, profitability and "Over 15,000 companies"; the 2026 valuation and revenue stay Unverified |

## Open questions

1. Is a manager-analytics app on Linear's API "competitive to the Service" under §2.2(g), given Insights and Dashboards? **Who:** a lawyer; Linear's developer relations.
2. What exactly does an EU workspace keep in the US, and does a customer's OAuth export to a desktop app count as a transfer the customer must document? **Who:** Linear's workspace-region page once reachable, Linear sales; **Lawyer**.
3. Are monthly prices $12 and $18, and did the October 2026 rise happen? **Who:** Linear sales or a trial checkout.
4. Does Insights accept Delegate as a slice in practice, and do Dashboards show agent spend? **Who:** a Business or Enterprise trial workspace.
5. Will Linear add outcome metrics for agent work (merge rate, rework, review findings) to Insights or the usage explorer? **Who:** Linear's changelog over the next quarter; Linear product team.
6. Will Anthropic ship a first-party Claude Code agent in Linear, and how would it sit beside DevScene? **Who:** Anthropic; the open request on Claude Code's issue tracker.
7. How do desktop-hosted agents such as Merlin meet the 5- and 10-second webhook rules without a server? **Who:** Merlin's docs or makers; fork 06.
8. What do Larridin and Jellyfish Agent charge, does any team pay for them on top of Linear, and do buyers anchor an add-on's price on Linear's seat or on the $29–59 category? **Who:** fork 06; vendor sales; buyer interviews.

## Fork verdict

Linear is a cheap per-member tracker ($10–16 a user a month) that gates charts to Business and dashboards to Enterprise. It gives managers throughput, cycle time, plan health and the spend of its own coding agent, but no measure of the quality of agent work. Since mid-2026 Linear has also been a coding-agent vendor, running Claude Code or Codex in its own cloud and reviewing PRs in Linear. That competes with DevScene's free core for the trigger-to-PR loop, not with a plan-tied manager view. Its free, open agent platform makes Linear a strong surface and a good data source for DevScene, though a delegation trigger needs an always-on webhook relay. The directory is discovery, not a sales channel, and a third-party analytics agent (Larridin) already sells agent cost and quality on Linear. The terms permit apps on a customer's own data but bar products "competitive to the Service" and let Linear withdraw the API at will, both **Lawyer** points. Confidence is high on plans, gates, the agent platform and rate limits; medium on agent-metric coverage, EU data scope and monthly prices; low on revenue and the 2026 valuation, which rest on aggregators.
