# Scene integration layer research — market demand

**Who reads this:** the maintainer deciding whether any paid route for the Scene suite has buyers behind it, and when to stop investing if none appear (R3.5, R3.6). **It owns:** the outside evidence on demand for an autonomous delivery harness and, briefly, for the other suite parts: surveys, companies that build their own, job posts and forums, competitors and their prices, and how DevScene's approach compares. **It does not own:** which paid line to draw (fork 05 and the synthesis), hosting (fork 07), services (fork 08), acquisition (fork 09), or licences (forks 04, 11).

## How this was researched

**Date and route.** Every web source was retrieved on **2026-11-29**, by web search and page fetch. Star and fork counts come from the GitHub REST API (`gh api repos/<owner>/<repo>`), and download counts from `api.npmjs.org`. Some primary pages refused automated fetches (Gartner and JetBrains Research, HTTP 403). Those claims are cited through the secondary page that reports them, and marked secondary.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented**: a source states it.
- **Inference**: my own conclusion.
- **Unverified**: only secondary sources state it, no source I checked states it, or sources disagree.

**Searches that found nothing:**
- an RFP or public tender for an agentic delivery harness;
- an Ask HN or Reddit thread asking for a tool shaped like DevScene;
- an Uber or Airbnb post on an internal coding-agent harness;
- a revenue figure for any open-source Claude Code harness;
- a solo or tiny-team maintainer selling a **licence or team key** for a Claude Code process or harness.

The last search used two queries, "solo developer paid Claude Code workflow framework license pricing team plan" and "paid Claude Code kit … one-time license". It did find a membership and some one-off kits; both are in §5.4.

**What DevScene is, for the comparison.** A Claude Code plugin and a Node CLI that turn a task prompt into a planned, implemented, independently reviewed and pushed branch. It runs locally or from a labelled GitHub issue on the adopter's own Actions, under the adopter's own Claude credential (`README.md:1-7`; `docs/remote-execution.md` → `## 9. Credentials and billing`). It has 2 stars and 2 forks (Documented, GitHub API). Its only promotion so far is two lightly read dev.to articles (`_brief.md` → R3.7), so every comparison of DevScene's numbers below measures promotion, not tested demand.

---

## 1. The answer in brief

- **Demand for the category is real, and the strongest buyers build their own.** Daily agent use is the norm in 2026 surveys, and Gartner names "harness engineering". Stripe merges over 1,300 agent PRs a week. Others report hundreds a week, or a share of all their PRs. Every one of them built its own harness.
- **Funded vendors and the model vendors serve the rest. The open-source niche is crowded and free.** Five free plan → implement → review harnesses or methods for Claude Code have 1.5 to 5.6 thousand stars each. Two orchestration products over Claude Code shut down in 2026, one of them for lack of a business model.
- **Verdict:** demand exists, and others serve it.
  - No evidence was found of a solo maintainer selling a harness licence or team key.
  - One solo precedent sells training and team membership around a free method. Small one-off kits sell for $9–$99 (Unverified).
  - Both fit the services route better than a licence (Inference, medium confidence).

---

## 2. Surveys: how far autonomous agents have spread

| Source | Finding | Kind |
|---|---|---|
| Stack Overflow 2025 survey, more than 49,000 respondents | "only 31% using [AI agents] currently", "17% planning to", "38% … not planning to"; "46% of developers said they don't trust the accuracy of the output"; 45% find "debugging AI-generated code is time-consuming" ([press release](https://stackoverflow.co/company/press/archive/stack-overflow-2025-developer-survey/)) | Documented |
| DORA 2025, "nearly 5,000 technology professionals" | 90% use AI at work. AI "amplifies what's already there". Adoption relates positively to throughput and negatively to stability. 90% of organisations have at least one internal platform, and platform quality correlates with getting value from AI ([Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)) | Documented |
| JetBrains Developer Ecosystem 2026, over 15,000 professional developers, May–July 2026 | About 90% use AI coding agents at least weekly, and 68% daily. Claude Code is used at work by 39% (3% in early 2025), Copilot by 21%, Codex by 16% ([Gigazine, reporting JetBrains](https://gigazine.net/gsc_news/en/20260824-ai-coding-agent-adoption-trends/); the [JetBrains post](https://blog.jetbrains.com/research/2026/08/ai-coding-agent-adoption-2026/) returned 403) | Documented, secondary |
| Gartner, software-engineering trends, 2026-11-18 | "by 2028, organizations with AI coding harness infrastructure will experience 60% fewer post deployment defects than those without". Harness engineering lets organisations "configure AI coding agents with the context, standards and guardrails" they need. By 2030, "70% of enterprises will sandbox agentic development workflows in preproduction environments, up from 10% in 2026". By 2028, "more than 70% of AI technology and service providers will leverage FDEs" (forward-deployed engineers), up from 10% ([CXOToday, reporting Gartner](https://cxotoday.com/software/from-vibe-coding-to-production-discipline-gartner-predicts-60-fewer-defects-with-ai-coding-harnesses-by-2028/); the [Gartner release](https://www.gartner.com/en/newsroom/press-releases/2026-11-18-gartner-identifies-the-top-strategic-technology-trends-in-software-engineering-for-2026-and-beyond) returned 403) | Documented, secondary |

**What teams want.** No survey asks. Distrust of output, DORA's stability penalty and Gartner's "standards and guardrails" describe the problem DevScene's reviewers and gates address; none shows buyers seek a separate product rather than configuring the agent they pay for (Inference).

**Claude Code's reach.** Anthropic stated "Claude Code's run-rate revenue has grown to over $2.5 billion; this figure has more than doubled since the beginning of 2026". It also stated "enterprise use now accounts for more than half of Claude Code's revenue" (Documented, [Anthropic, 2026-02-12](https://www.anthropic.com/news/anthropic-raises-30-billion-series-g-funding-380-billion-post-money-valuation); secondary: [Constellation Research](https://www.constellationr.com/insights/news/anthropics-claude-code-revenue-doubled-jan-1)). npm counted 69.5 million downloads of `@anthropic-ai/claude-code` in the month to 2026-11-28 (Documented, `api.npmjs.org`).

---

## 3. Who builds their own, and why

| Company | What it built | Built on | Scale stated | Reasons given | Kind |
|---|---|---|---|---|---|
| Stripe | Minions, unattended one-shot agents: a devbox, the change, lint, CI, then a PR for human review | A fork of Block's goose; agent steps interleaved with deterministic git, lint and test steps | "over a thousand" merged a week (Part 1); over 1,300 (Part 2) | Hundreds of millions of lines, homegrown libraries LLMs don't know, regulatory duties. Reuses human dev tooling. Agent rule files are "applied conditionally by subdirectory". An internal MCP server holds more than 400 tools | Documented ([Part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents), [Part 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2)) |
| Spotify | Honk, a background coding agent in Fleet Management | Claude Agent SDK, in a container "with limited permissions" ([Part 3](https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3)) | 1,500+ merged PRs (Part 1); 650+ a month, about 150 a week ([Anthropic](https://claude.com/customers/spotify)) | "Instead of adopting an off-the-shelf coding agent as it is, we decided to build a small internal CLI": to swap agents and models freely, and to add its own linting, diff judging and tracing | Documented ([Part 1](https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1)) |
| HubSpot | Crucible: each agent run is a Kubernetes Job | Claude Code as the main agent, with OpenCode also supported | 7,000+ fully AI-generated PRs merged in about six months, about 270 a week | First, the "quickest way to begin showing results". Then, "replicating our developer environment with an external provider quite challenging". It also avoids the "authentication/network access concerns" of an external product | Documented ([HubSpot](https://hubspot.engineering/blog/cloud-coding-agents-at-hubspot/)) |
| Ramp | Inspect: agents with the same access to tests and tools as engineers | Modal sandboxes, Cloudflare Durable Objects (InfoQ) | "~30% of all pull requests merged to our frontend and backend repos" | "Owning the tooling lets you build something significantly more powerful than an off-the-shelf tool will ever be. After all, it only has to work on your code." | Documented ([Ramp](https://builders.ramp.com/post/why-we-built-our-background-agent); [InfoQ](https://www.infoq.com/news/2026/01/ramp-coding-agent-platform), secondary) |
| Checkout.com | Agent HAL | Not stated | "18% of all pull requests opened" | Built "to work inside our process, not alongside it": work arrives from "a labelled ticket, a scheduled job, or activity on a pull request it already owns". Thin tickets are sent back. A "separate review persona … with its own fresh context" reviews the work. PRs face "the same gates as any human's", including "a named approver, nothing auto-merged" | Documented ([Checkout.com](https://www.checkout.com/blog/how-agent-hal-ships-software-checkout-com)) |
| Bitrise | Its own agent | Own code, with a provider-agnostic message store | Not stated | Claude Code's "closed-source nature posed too much long-term risk", plus breaking interface changes; Codex, Gemini and OpenCode were judged weaker | Documented ([Bitrise](https://bitrise.io/blog/post/choosing-the-best-ai-coding-agent-for-bitrise)) |

**The reasons fall into three kinds,** and each says something different about a product that "adapts to the project" (Inference):

| Reason kind | Who gives it | Does DevScene's adapt-to-the-project approach answer it? |
|---|---|---|
| **Infrastructure reach:** dev boxes, internal tool servers, test selection, network and auth | Stripe, HubSpot, Ramp | **No.** DevScene adapts conventions documents and a layer list (`devscene.config.json`), not infrastructure. These companies need the agent inside systems no outside product sees |
| **Vendor and lock-in risk:** closed agents, breaking changes, model swapping | Bitrise; Spotify | **No.** DevScene is "Claude-bound today" (`README.md:258`), which is exactly the lock-in these companies avoid |
| **Process fit:** work from labelled tickets, readiness checks, a separate fresh-context reviewer, the team's own gates and approvers | Checkout.com; Stripe's deterministic steps and CI-round cap; in part Ramp ("it only has to work on your code") | **In part.** DevScene's labelled-issue trigger, configurable layers and gates, and its chain of separate reviewers are close to what Checkout.com describes. A company that values this still has to want it from an outside tool rather than build it |

**Publication bias (Inference).** Companies that build write engineering posts about it; companies that buy a vendor agent rarely do. So the sample over-represents builders. It shows that some large companies build. It does not show what share of companies build rather than buy.

**What this implies (Inference).**
- These companies converge on DevScene's pattern: an isolated working copy, deterministic gates between agent steps, a capped number of fix rounds, and human review of a PR. That supports DevScene's design. It also makes the design common knowledge.
- The plausible buyer is a company too small to build its own Crucible and too particular for a vendor agent: one that wants Checkout.com-style process fit without building it. No source measures how many such companies exist (Unverified).

---

## 4. Job posts and forums

- **Documented:** a Randstad listing (2026-09-09) for an "agent harness engineer" in Shanghai, to "design and implement a centralized coding harness that integrates generative AI with internal developer systems" ([listing](https://www.randstad.com/jobs/agent-harness-engineer_shang-hai-_47409238/)). Similar roles at Apple, Zencoder, MaintainX, Temporal and Polygon appear only in aggregator snippets (Unverified).
- **Inference:** job posts are demand for the skill, each a company choosing to build.
- **Forums:** no thread asks for a tool like DevScene; practitioners show their own setups, such as a 10-point Show HN ([HN](https://news.ycombinator.com/item?id=48520757)).

---

## 5. Competitors

### 5.1 Commercial and platform-vendor agents that take a task to a reviewed PR

| Product | What it does | Where it runs | Price (Documented unless marked) |
|---|---|---|---|
| GitHub Copilot cloud agent | It can "research a repository, plan changes, and implement them in the background". Custom agents, skills and hooks; code review; Agent Merge works failed workflows and merge conflicts ([docs](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent)) | A cloud sandbox, an Actions runner (59-minute limit), or a custom environment | Pro $10, Pro+ $39, Max $100 a month; Business $19 and Enterprise $39 a seat ([plans](https://docs.github.com/en/copilot/get-started/plans)) |
| GitHub Agentic Workflows (`github/gh-aw`; 5,717 stars; MIT) | Markdown workflows compiled to Actions. "Built-in AI engines include GitHub Copilot, Claude Code, OpenAI Codex, Google Gemini, and Pi." "Agent jobs are read-only and sandboxed by default." Writes go through validated `safe-outputs` jobs (README) | The customer's Actions | Free, plus engine and Actions costs |
| Claude Code GitHub Actions (`anthropics/claude-code-action`; 10,125 stars; MIT) | `@claude` can "turn issues into pull requests"; an automation mode runs on any event; it installs plugins from a marketplace before it runs ([docs](https://code.claude.com/docs/en/github-actions)) | The customer's runners | Free, plus Actions minutes and API tokens or the subscription |
| Claude Code Review | "Several agents" read each diff in parallel; a verification step filters false positives; findings are ranked and posted inline. Tuned by `REVIEW.md` and `CLAUDE.md` ([docs](https://code.claude.com/docs/en/code-review)) | Anthropic infrastructure | Team and Enterprise plans; billed on tokens, "no flat per-review price" ([costs](https://code.claude.com/docs/en/code-review-costs)) |
| OpenAI Codex | Cloud tasks; a CLI (Apache-2.0, 136,738 stars); review on GitHub via `@Codex` ([pricing](https://learn.chatgpt.com/docs/pricing)) | OpenAI cloud or local | Plus $20; Pro from $100; Business $20 a user billed annually ($25 monthly); Enterprise on contract |
| Devin | Cloud agents, multiplayer sessions ([pricing](https://devin.ai/pricing)) | Cognition's cloud; a VPC on Enterprise | Free; Pro $20; Max $200; Teams $80 a month for up to 100 users; Enterprise custom |
| Factory | Agents on desktop, CLI and SDK ([pricing](https://factory.com/pricing)) | Factory's servers; on-premise on Enterprise | Free with your own inference; Pro $20, Plus $100, Max $200; Teams $60 plus $40 a seat, up to 10 seats |
| Cursor | Agents and cloud agents in the editor | Cursor's cloud | Teams Standard $32 a seat annually ($40 monthly); Premium $96 ($120) ([blog](https://cursor.com/blog/teams-pricing-june-2026)) |
| Kiro, Tessl | Spec-driven tools ([Kiro](https://kiro.dev/pricing/), [Tessl](https://tessl.io/pricing)) | Their own services | Kiro Pro $20 to Power $200, teams $20 a seat; Tessl Team $100 a month |
| OpenHands | MIT-licensed agent platform ([pricing](https://openhands.dev/pricing); 94,533 stars) | The customer's servers | Free; Teams $500 a month for 10 users plus $50 a seat, capped at 5,000 sessions; Enterprise custom |

**Consolidation.** Google is winding Jules, its asynchronous coding agent, down into Antigravity, for a "unified experience" ([TechRadar](https://www.techradar.com/pro/google-kills-off-jules-its-ai-coding-agent-which-promised-to-do-all-the-jobs-you-didnt-want-to)). The exact dates come from secondary coverage, and TechRadar's text disagrees with it on the read-only year (Unverified).

### 5.2 Open-source harnesses and methods for Claude Code

Star counts are from the GitHub API on 2026-11-29 (Documented). The capability claims were not checked against the code.

| Repository | Stars | Licence | Claims |
|---|---|---|---|
| `obra/superpowers` | 329,422 | MIT | Agentic skills framework and development methodology |
| `github/spec-kit` | 152,813 | MIT | Spec-driven development toolkit |
| `ruvnet/ruflo` (was claude-flow) | 82,634 | MIT | "The original agent harness" |
| `Fission-AI/OpenSpec` | 75,965 | MIT | Spec-driven development |
| `bmad-code-org/BMAD-METHOD` | 55,874 | MIT (in its LICENSE file; the API reports `NOASSERTION`) | "Agile AI Driven Development" |
| `wshobson/agents` | 43,040 | MIT | Plugins, agents and skills |
| `eyaltoledano/claude-task-master` | 28,570 | MIT plus Commons Clause | Task management for AI editors |
| `SuperClaude-Org/SuperClaude_Framework` | 23,963 | MIT | Commands, personas, workflows |
| `automazeio/ccpm` | 8,477 | MIT | GitHub Issues and worktrees for parallel agents |
| `buildermethods/agent-os` | 5,644 | MIT | "injecting your codebase standards and writing better specs" |
| `Chachamaru127/claude-code-harness` | 3,229 | MIT | "Autonomous Plan→Work→Review" |
| `PolyArch/humanize` | 1,625 | not stated | Claude implements, Codex reviews |
| `umputun/ralphex` | 1,525 | MIT | Plan execution with multi-agent review |
| `firu-daniel/devscene` | 2 | Apache-2.0 | This project |

### 5.3 Orchestrators over Claude Code that tried to charge

- **Terragon.** "Delegate work to coding agents in the cloud": Claude Code, Codex and others ran in sandboxes on the customer's own subscription, and opened PRs. The repository is "an open-source snapshot of Terragon at the time of shutdown", dated 2026-01-16 (Documented, `terragon-labs/terragon-oss` README). No reason is stated.
- **Vibe Kanban** (28,850 stars).
  - bloop (Bloop AI Limited) shut it down on 2026-04-10. The announcement says "Thousands of software engineers use Vibe Kanban every day", but "the vast majority are free users and we couldn't find a business model that we could get excited about" ([announcement](https://www.vibekanban.com/blog/shutdown)).
  - It continues as community open source (Documented).
- **Conductor** runs parallel agents on a Mac ([site](https://conductor.build/pricing)). A $50-a-month Pro tier is reported (Unverified: the page I fetched showed no price).

**Inference:** Vibe Kanban stopped for lack of a business model despite a following, which a promoted DevScene would at best reach. Terragon, the closest analogue to a hosted DevScene, shut down for reasons it did not state.

### 5.4 Solo makers who charge around a Claude Code process

- **Builder Methods.** Brian Casel publishes Agent OS free, under MIT (5,644 stars). He sells "Builder Methods Pro: the community for building with AI" (Documented, [buildermethods.com/pro](https://buildermethods.com/pro)).
  - It includes courses (one is "Build with Claude Code"), monthly live sessions, starter "Build Kits", and team seats managed from one account.
  - It costs "$299/year" for an individual and "$299 per seat per year" for a team.
  - It charges for training and community, not for a licence to the method's code.
- **One-off kits.** Agents, skills and commands are sold as single downloads: ClaudeKit ($49–$99, with prices that conflict across its own pages), SummonAI Kit ($99) and Switch Kit ($9–$39). These are vendor and deal pages, and ClaudeKit's pricing page returned 403 (Unverified). No sales figures were found.

**Inference:** solo makers do earn around a free Claude Code method. The forms with evidence behind them are a per-seat membership with training, or a cheap kit. Neither is a team licence for a harness. The membership is fork 08's services route in another form.

---

## 6. How DevScene's approach compares

| DevScene trait | Who else has it | Evidence for differentiation | Kind |
|---|---|---|---|
| **Conventions-driven:** `/devscene:analyze` writes per-layer documents that reviewers check against | Stripe's rule files per subdirectory; Agent OS; Code Review's `REVIEW.md` and `CLAUDE.md`; Copilot custom agents; Spec Kit, OpenSpec, Kiro, Tessl, Task Master | Per-layer documents written from the code, each with a layer-scoped reviewer, cut finer than one rules file. Agent OS is the closest free analogue, and it is promoted by its author's paid community. No source shows buyers asking for the finer cut | Inference |
| **Multi-reviewer chain:** layer, branch, architecture, skeptic and plan reviewers, plus a meta-review | Code Review ("several agents" plus verification); Checkout.com's separate review persona; ralphex and claude-code-harness review stages | Multi-agent review is now part of Anthropic's own product. DevScene goes deeper, at a token cost, and no evidence ties that depth to purchase | Documented (others); Inference |
| **User's own Claude login** | Terragon, Vibe Kanban, Conductor, Factory Free, OpenHands, Claude Code Action | Common, and it did not keep Terragon open. For teams, Anthropic's terms push shared runs onto API keys (`docs/remote-execution.md` → `## 9. Credentials and billing`) | Documented; Inference |
| **Runs on the customer's Actions** | Copilot (Actions runner), gh-aw, Claude Code Action, Codex review | Not unique, and two of these are free from the platform vendors. Claude Code Action can install a plugin first (Documented, [docs](https://code.claude.com/docs/en/github-actions) → `### Run a skill`); DevScene chose its own watcher job instead (`docs/remote-execution.md:124`) | Documented; Inference |
| **Unattended end to end:** parks, resume, usage gate, gates, QA | Stripe Minions, Checkout.com HAL, Copilot agent plus Agent Merge, Devin, Factory | The same ground is covered in-house and by funded vendors. No evidence was found of outside use of DevScene's version | Inference |

**Net (Inference).** DevScene's edge is depth of process, the kind Checkout.com built for itself, not a capability no one else has; depth is hard to demo.

---

## 7. Willingness to pay and price points

**Documented:** companies pay for the category. The seat prices are in §5.1, and Claude Code passed a $2.5 billion run-rate, more than half of it enterprise (§2). Almost every price in §5.1 bundles inference or hosted compute. These are the prices found without bundled inference:

| Offer | Price | Charged for |
|---|---|---|
| OpenHands Teams, self-hosted, with the customer's own model key | $500 a month for 10 users | Identity, RBAC, SSO, budgets, integrations, support |
| Builder Methods Pro | $299 a seat a year | Training, community, kits |
| Claude Code kits | $9–$99 once (Unverified) | Agents, skills, commands |

No revenue figure was found for any of them.

**Inference:** the orchestration layer is the thin part of the bill and must justify itself against the vendors' free action, bundled review and free gh-aw. The one self-hosted, own-key team price sells governance, from OpenHands (94,533 stars, about $24M raised; `docs/paid-team-layer-research.md` → `### F3`). The pressure runs downward: Code Review, Agent Merge, gh-aw, Jules folded into Antigravity.

---

## 8. Demand for the other suite parts (R3.1)

This maps the evidence above onto each suite part, as if built. No separate demand search was made for RagScene, GraphScene or TraceScene.

| Part | Analogues | Demand evidence | Kind |
|---|---|---|---|
| **Team features** (roles, permissions, approvals, budgets, audit, cross-member analytics) | OpenHands Teams; Devin Teams (SSO, cost controls); Factory Business (SSO, audit logs); Tessl Enterprise; Langfuse `ee/` (`docs/paid-team-layer-research.md` → `### F3`) | The clearest thing vendors charge for. Each bundles it with its own agent or hosting; none sells it as an add-on to someone else's harness | Documented (prices); Inference |
| **Studio** (a board app over runs) | Vibe Kanban; Conductor (Unverified price); Terragon's dashboard | A board over coding agents draws users (28,850 stars), but in the one case with a stated reason it did not earn | Documented; Inference |
| **TraceScene, run analytics** | Langfuse, Arize Phoenix (`### F3`); Code Review's analytics dashboard; Spotify's tracing | Paid observability exists as hosted or EE products, and vendors fold run analytics into their own dashboards. Nothing found on tracing Claude Code runs as a separate purchase | Inference; not searched further |
| **RagScene** | Stripe's tool server and context steps | Not searched here; fork 06 and `docs/rag-extraction-research/` own it | — |
| **GraphScene** | Microsoft Agent Framework's declarative workflows, LangGraph (fork 01) | Fork 01 found no standalone demand. gh-aw now gives agent workflows as Markdown files compiled to Actions, free | Documented (gh-aw); Inference |

---

## 9. Size and reachability for a solo maintainer, and the stop signal

**The niche** (Inference): teams on Claude Code who want unattended plan → implement → multi-review → gates → PR on their own Actions. They do not build it themselves, and Claude Code Action, gh-aw, Copilot's agent or Code Review are not enough for them.

**Its size cannot be measured from public sources** (Unverified). For: 39% workplace use of Claude Code and Gartner's harness trend (both secondary), large free methods, one solo maker selling seats. Against: the strongest buyers build, vendors bundle agent and review into seats already bought, free projects with thousands to hundreds of thousands of stars fill discovery, a gap promotion would have to close (R3.7), and two orchestration products shut down in 2026.

**Reachability** (Inference). Vendor routes are one click away. DevScene is found only through GitHub and the plugin marketplace, and has not been promoted (R3.7), so its reach is untested; what promotion would take is fork 08's and fork 12's question, and Builder Methods shows one solo pattern (content and a paid community). The evidenced earning routes are services and per-seat training (Builder Methods; Gartner's FDE forecast, secondary).

**The stop signal.** These are proposals for the maintainer to set; no source gives a threshold.
1. **Before building paid code:** publish one concrete, priced offer, for setup or for a team membership. Run it for a fixed window, for example three months, with direct outreach to teams already on Claude Code.
2. **Stop paid-line work** if no team starts a paid or committed pilot in that window. Vibe Kanban shows that use without payment is a known failure mode, so stars or downloads do not count as a pass.
3. **Stop growth features for outside adopters** if no outside repository adopts DevScene in the same window, judged by issues, forks with commits, or contact. Keep it as the maintainer's own tool.
4. **Reopen only on a new signal:** an inbound request, a pilot, or a gap the vendors leave.

---

## Open questions

1. **Is there any paying team?** Only a real offer answers it.
2. **Do the "too small to build, too particular for a vendor" companies exist** on Claude Code? Interviews would tell.
3. **Do the vendors' pieces already satisfy them?** Run one task through Claude Code Action with Code Review, gh-aw, Copilot's agent and DevScene; compare quality, findings, tokens and setup time. This also measures whether DevScene's review depth pays.
4. **Can DevScene run as a plugin inside `claude-code-action` or as a gh-aw step?** It would cut the cost of trying it (`docs/remote-execution.md:124`).
5. **What does Builder Methods Pro earn from team seats?** It is the nearest solo precedent.

## Fork verdict

Demand for autonomous, reviewed delivery is real and growing: daily agent use is the norm, Gartner names harness engineering, and Stripe, HubSpot, Ramp and Checkout.com publish agent PR rates of over 1,300 a week, about 270 a week, 30% and 18%.

It is not demonstrated demand for a product like DevScene:
- DevScene's adapt-to-the-project approach answers one of the builders' three kinds of reason, process fit, and only in part; the published sample also over-represents builders.
- Platform and funded vendors serve the rest, at seat prices that increasingly include agent, review and the Actions route; free projects crowd the niche, and Vibe Kanban stopped for lack of a business model.
- No solo maintainer was found selling a harness licence or team key; the one precedent sells training per seat around a free method.

Finding: "demand exists but is served by funded competitors, platform vendors and in-house teams". Test services or paid training with one priced offer and a fixed stop date before building paid code.

Confidence: high that the category has demand and strong competition; medium on what follows for DevScene; low on the niche's size, which no public source measures.

## Review response

Review: `reviews/10-market-demand.md` (FAIL). I re-checked each claim before applying it. The verdict holds, and the solo-maintainer finding is narrowed.

**Must Fix**

| # | Finding | Response |
|---|---|---|
| 1 | Spotify quotes | **Applied.** Part 3 says only "a container with limited permissions". The Part 1 "Instead of adopting …" quote is added |
| 2 | "Thousands a week" | **Applied.** Per-company rates now in §1, §3 and the verdict |
| 3 | Missing solo-maintainer search | **Applied.** Both queries listed. Builder Methods Pro ($299 a seat a year, Documented) and Agent OS added in §5.4, with kits (Unverified). The finding is narrowed to licences and team keys |

**Should Fix**

| # | Finding | Response |
|---|---|---|
| 1 | Reasons by kind, publication bias | **Applied** (§3 table and note) |
| 2 | Ramp quote | **Applied.** Ramp's own post is now quoted; InfoQ kept as secondary |
| 3 | Gartner FDE wording | **Applied.** In §2, verbatim |
| 4 | $2.5B attribution | **Applied.** Anthropic's 2026-02-12 announcement is primary |
| 5 | Terragon | **Applied.** "Reason not stated" |
| 6 | gh-aw | **Applied** (§5.1, §6, §8) |
| 7 | Agent OS, Task Master | **Applied.** Task Master is MIT plus Commons Clause |
| 8 | Jules | **Applied** (§5.1). Dates Unverified: TechRadar disagrees with other coverage |
| 9 | R3.1 map | **Applied** (§8) |
| 10 | Hiring-reader row | **Applied.** Dropped |
| 11 | Cuts | **Applied.** §1 down to three bullets; Gartner 2026-06-24 and Octoverse rows, §7's repeat list and the self-adopted row dropped; description down to two sentences; Kiro and Tessl merged. Part of the saving went on the additions |

**Nice to Have**

| # | Finding | Response |
|---|---|---|
| 1 | BMAD licence | **Applied.** MIT, per its LICENSE file |
| 2 | HN link | **Applied** |
| 3 | Vibe Kanban date, company, wording | **Applied** |
| 4 | Copilot Max, plans page | **Applied** |
| 5 | Factory 10-seat cap | **Applied** |
| 6 | Terragon wording | **Applied.** The README's "Delegate work to coding agents in the cloud" is quoted |

**R3.7 (coordinator, added during revision): applied.** DevScene's 2 stars and 2 forks are now read as the absence of promotion, not tested demand (method section). The star ratios against Vibe Kanban, Agent OS and the free harnesses are removed or reframed (§5.3, §6, §9), and reachability is marked untested. The verdict does not rest on DevScene's own numbers, so it is unchanged.
