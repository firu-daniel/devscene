# Funding research — What teams with coding agents buy next

**Who reads this:** the maintainer, choosing a direction for DevScene Studio (F5) or a product to add beside the suite (F6), and the author of the revision of fork 05. **It owns:** who pays now for products next to coding agents, what those buyers say is missing, whether a small seller earns there, and whether offering the full suite helps. **It does not own:** the general AI market (`docs/ai-demand-research/`), manager analytics (`docs/studio-manager-edition-research/`), the funding routes or the 90-day plan (forks 03–05).

## How this was researched

- **Date and route.** 2026-12-18. Web search, then pages downloaded and read as text; GitHub issues and star counts through the GitHub API; this repository's code and Studio's checkout, read only. `SIL` is `docs/scene-integration-layer-research/README.md`; `SME` is `docs/studio-manager-edition-research/README.md`.
- **Statements.** **Documented:** the linked page states it, which for a vendor's own revenue or customer count means *the vendor says so*, not that it was audited. **Inference:** my conclusion. All sizes in hours, rankings and fit judgements are Inference. **Unverified** is marked.
- **Signal strength.** Strong: revenue, or a price with named customers. Medium: a price, or a company building the thing for itself. Weak: stars, funding, launches, surveys paid for by a seller.
- **Limit.** The search quota ran out twice. Buyer complaints come from one survey, one compliance forum, GitHub issues and the reviewer's Hacker News searches. Indie Hackers refused a direct read; Reddit and G2 are not covered.
- **Revision.** Rewritten the same day after review; every finding was checked on its primary page first.
- **Search summaries were checked against the pages.** One summary gave the solo product Instify $85,000 a month. Its page says $60 in all.
- **Searched, nothing found:** revenue or a named customer for any small seller of agent audit or change records; a budget line for agent evidence; a published price or named client for setting up coding agents with a risk policy.

## 1. The answer in brief

1. **No product direction here has payer evidence that a newcomer could reach.** Review of agent-written code has real payers, but it is crowded and sells at about a dollar a review.
2. **The change record is dropped as a product direction.** I found no one paying for it alone. At least two small sellers offer it, with no visible uptake, and the larger tools are absorbing it. It stays as one deliverable inside setup work.
3. **The review queue is dropped as a build.** CodeRabbit, Linear and Unblocked already ship it.
4. **Paid setup stays first,** reworded: a written risk policy for agent-made changes, and the controls that enforce it. Others offer this service; no page I read shows a price or a client. It is a better-aimed question, not a proven market.
5. **The full suite probably lowers the odds of the first sale** and may help later ones (§6).

## 2. What changed since the November research

| Change | Date | Meaning |
|---|---|---|
| CodeRabbit says it passed [$100M ARR](https://coderabbit.ai/blog/coderabbit-100-million-arr), from $10M "in just over a year", with more than 20,000 customers | 12 Nov 2026 | Older than the November research, which **missed it**. The clearest proof that teams buy something *beside* their coding agent |
| Anthropic shipped [reports](https://techcrunch.com/2026/10/28/anthropic-just-launched-tools-to-show-companies-what-their-ai-spending-is-buying/) on what a team produced, what it cost and where its workflows broke down, plus pooled budgets | 28 Oct 2026 | Also earlier. Weakens a cost or team-activity view further than `SME` assumed |
| Vanta's chief executive said it reached [$400M ARR](https://dealroom.co/news/179991-vanta-hits-400m-arr-adding-100m-in-seven-months/) (secondary) | 8 Dec 2026 | **New.** Compliance spending is still speeding up |
| Vanta published how it lets [AI approve code changes](https://www.vanta.com/resources/using-ai-to-approve-code-changes-at-vanta) and stay auditable | 10 Dec 2026 | **New.** The market leader works on the policy problem in §4.1 itself |
| Aikido raised $370M; it says [revenue rose fivefold](https://futurumgroup.com/insights/aikido-raises-370m-to-build-a-platform-from-the-developer-up/) since January | Reported 4 Dec 2026 | **New.** Security buyers pay, from a funded European seller |
| Conductor, now Meta's, offers [shared workspaces and cloud agents](https://conductor.build/pricing); its latest release is 17 Dec 2026 | Current | A shared board over agents now has a giant behind it |

**What did not change.** No small seller with meaningful published revenue from a coding-agent harness was found, and still no direct buyer evidence for Studio's team view. Two new data points agree with that: [Instify](https://trustmrr.com/startup/instify), a board that dispatches Claude Code and Codex, shows $60 of revenue in all since April 2026; [LevelCode](https://trustmrr.com/startup/levelcodeai), an open-source agent editor, shows three subscriptions and $109 a month. Both are payment-synced. Neither shows how hard it was promoted.

## 3. The areas side by side

| Area | Payer evidence | Held by; bundled by the platforms? | Small seller earning? | Needs DevScene first? |
|---|---|---|---|---|
| **Review of agent code** | **Strong** | CodeRabbit, Greptile, Qodo; Claude Code Review, Copilot, Bugbot | Kodus is a small open-source rival with a price; revenue not published | No |
| **Records of agent changes** | **Weak.** Compliance spending in general is context only | Vanta, Kosli, Chainloop; Qodo and GitHub keep much of it | Sellers exist, no uptake seen (§4.1) | No |
| **Security of agents and code** | **Strong** | Snyk, Aikido, StepSecurity; vendor scanners | None found | No |
| **Test and QA automation** | Medium | QA Wolf, Momentic; CodeRabbit Verify | None found | No |
| **Cost and usage tracking** | Medium, tied to reselling tokens | Anthropic's and GitHub's own; free tools | **LLM Gateway**, as a gateway; [Tokenome](https://tokenome.ai/) lists $24 a seat, free in beta | No |
| **Context and memory** | Medium: prices only | Context7, Unblocked, Mem0; free built-in memory | None with published revenue | No |
| **Workflow automation** | **Strong** | n8n, Zapier; GitHub Agentic Workflows, free | n8n-type services (earlier research) | No |
| **Ticket to pull request** | **Strong** for trackers | Linear, with its own agent; GitHub | Instify: $60 | Studio: yes, today |
| **Control and approval of agents** | Weak: prices only | Claude Approvals, GitHub's agent control plane, Unblocked | [Agentic Control Plane](https://agenticcontrolplane.com/pricing): $100 a month for 25 agents; no revenue published | Partly |
| **Migration work by agents** | Medium | AWS Transform, partly free; Moderne | As services only | No |

## 4. The areas in detail

### 4.1 Records and rules for agent-written changes

**General compliance money does not reach this far.** Vanta reported [$300M ARR and 16,000 customers](https://vanta.com/resources/vanta-crosses-300m-in-arr-as-growth-accelerates) in April, and the December report says more than 20,000. Comp AI's [listing](https://trustmrr.com/startup/comp-ai) shows two very different figures: **$997,591** of payments in the last 30 days, and **$24,699** of monthly recurring revenue from 80 active subscriptions. The first counts cash received, the second subscriptions that repeat. The page does not explain the gap; annual or one-off payments are possible. It also reports a $34M Series A. None of this shows a budget for records of agent changes.

**What three companies did**

| Company | What it built | What it points to |
|---|---|---|
| [Vanta](https://www.vanta.com/resources/using-ai-to-approve-code-changes-at-vanta) | A system that approves low-risk pull requests with no human. Its automated approval rate is 20–30%. It logs every decision | Building in-house. The log serves the approver; it is not a record of every agent change |
| [Fin](https://ideas.fin.ai/p/ai-is-approving-our-pull-requests) | The same kind of approver; over 19% of pull requests pass with no human reviewer. Those are "labelled, logged, and queryable" | Building in-house |
| [Funnel](https://funnel.io/devblog/the-integration-of-ai-code-reviews-at-funnel) | No evidence tool. It added Copilot and Cursor Bugbot as reviewers. Their saved GitHub comments are the audit trail | Buying reviewers, and **not** needing a separate record |

What the first two needed was a rule for which changes may skip a human.

**The forum thread, in full.** In a [Vanta customer thread](https://community.vanta.com/x/grc/nwnr9uwkwu1y/ai-only-code-reviews-and-soc-2-change-management-e) from June 2026, one customer asks how others define approval, stop Vanta flagging automated merges, and satisfy auditors. Another has asked Vanta "to be able to pull in claude code reviews". That is an import into a tool already paid for. **Nobody there asks to buy anything.** The same customer relays his auditor's view, second-hand:
- Review with no human is not accepted as standard. What matters is "a controlled, accountable, risk-based process".
- For SOC 2, AI in review is accepted, "provided control activities exist around the AI tool/agent".
- "Existing artifacts unchanged … only reviewer identity changes."
- AI review adds four things, all about governing the *reviewing agent*: who can access or change it, monitoring for drift, the pipeline's configuration, and security thresholds. None is a per-change record of request and plan.

[Amp](https://ampcode.com/notes/thats-not-soc-2-compliant) adds that its auditors "didn't ask us for pull requests; they asked what our change process was". The need is for a defined process; the records mostly exist already.

**Small sellers have tried**

| Seller | Offer | Sign of uptake |
|---|---|---|
| [CodeAgent Ledger](https://my-codeagentledger.pages.dev/pricing/) | Attribution, reviewer and override chain, audit exports: $49, $199 and $599 a month, half that billed yearly | No customer named on the pages read |
| [EvidentTrail](https://news.ycombinator.com/item?id=47151920) | GitHub App: flags AI-assisted commits, checks a human reviewed them, maps to SOC 2 and ISO 27001 | At launch, "no users yet"; 2 points. Today's state not established |
| [notari](https://github.com/manumarri-sudo/notari), [patchwork-audit](https://github.com/JonoGitty/patchwork-audit), open source | Signed checks, audit evidence | 0 and 3 stars |
| [Gryph](https://github.com/safedep/gryph), open source | Policy rules for coding agents, and a local audit log of what they did | 186 stars |

How hard they promoted is unknown, so this is weak evidence against the idea, not proof. But it is no longer an untried one.

**Who can absorb it.** [Qodo](https://www.qodo.ai/glossary/what-is-audit-trail-in-code-review/) keeps review history on each pull request and records why findings were dismissed. [Kosli](https://www.kosli.com/) and [Chainloop](https://chainloop.dev/pricing) sell delivery evidence, without public prices. GitHub's [agent control plane](https://github.blog/changelog/2026-02-26-enterprise-ai-controls-agent-control-plane-now-generally-available/) marks agents in the Enterprise audit log. [Claude Approvals](https://code.claude.com/docs/en/approvals.md), in public beta on Team and Enterprise, applies a written policy on github.com; it is not available with Zero Data Retention, the HIPAA configuration or customer-managed keys.

**How much it hurts.** In LeadDev's [survey](https://leaddev.com/wp-content/uploads/2026/11/FINALL-AI-Code-Review-Report-2026.pdf) (377 people, 325 finishing; September–October 2026; sponsored by CodeRabbit), 3% call security or compliance approval their biggest bottleneck. 56% can always trace an AI-assisted change to a human approver, and 25% in most cases: 81% mostly can.

**What a record could hold**

| Field | A team without DevScene | A DevScene run |
|---|---|---|
| Pull request, linked issue, reviews, checks, merger | Yes, from GitHub | Yes |
| That an agent wrote it | Only if a bot account, label or commit trailer says so | Known inside the run; **not visible from GitHub's attribution**, which the unattended profile sets to empty (`cli/templates/claude/settings.autonomous.json`) |
| Who instructed the agent | Not reliably; needs agent logs or a written rule | Partly: in the task prompt, not in the structured record |
| The plan | Only if the team writes one down | Yes |
| Proof it was not edited | GitHub's own log, where available | No: the files sit on a branch a writer can change |

So the promise "who asked, what was planned" cannot be kept for most teams. A GitHub-only tool would miss DevScene's own unattended runs.

**Size.** 60–100 hours gives a command-line **prototype, not sellable**: GitHub facts, one forge, unreliable agent detection, no tamper evidence. Something sellable also needs a GitHub connection, accounts, upgrades and support. Studio's main process has window, log and origin code, and no GitHub or DevScene adapter. Use fork 05's 250–400 hours as the floor, not an addition to it.

### 4.2 Independent review of agent-written code

**Who pays.** CodeRabbit, as above; it names Dialpad and Questrade as customers.

| Seller | Price |
|---|---|
| [CodeRabbit](https://www.coderabbit.ai/pricing) | From $1 a review; older seats $30, $60 and $90 a month |
| [Greptile](https://www.greptile.com/pricing) | $1 a credit, no seat fee |
| [Qodo](https://www.qodo.ai/pricing/) | About $1.55 a review on average |
| [Cursor Bugbot](https://cursor.com/blog/may-2026-bugbot-changes) | $1.00–1.50 a run on average; was $40 a seat |
| [Claude Code Review](https://claude.com/blog/code-review) | "Generally average $15–25" (launch post); the docs now give [no flat price](https://code.claude.com/docs/en/code-review-costs) |
| [Kodus](https://kodus.io/pricing), open-source core | $10 a developer, plus the buyer's own model key. Says 5,000 teams; no revenue published |

**What buyers say** (the same survey):
- 45% name review capacity as the biggest drag on delivery. Only 18% say reviewers consistently have enough context.
- On knowing which changes need deeper scrutiny: 25% flag every change, **44% flag high-risk work only**, 24% flag nothing. The report's headline "68%" adds the last two. It does not mean 68% have no triage.
- Of AI review tools, 70% worry about false positives and noise, and 44% cite cost. Only 18% use a specialised third-party tool.

CloudBees' survey of 450 European leaders found that [83% budget for AI coding licences, 38% for review time](https://techinformed.com/efficiency-gains-from-ai-coding-can-be-lost-in-review/). It is a vendor too.

**The review queue already ships**
- [CodeRabbit Triage](https://coderabbit.ai/blog/rethinking-pr-triage-from-first-principles) ranks pull requests P0 to P3, gives reasons, and names one next action and who owes it. Its [pricing page](https://www.coderabbit.ai/pricing) lists review guidance by risk and effort.
- [Linear](https://linear.app/pricing) has a review queue on every plan, Free included, and guided reviews from Basic at $10.
- [Unblocked](https://getunblocked.com/answers/risk-assess-pull-requests-skip-human-review/) scores each change against a policy file, with a reason, and can approve low-risk ones.

**Decision: not a direction.** The pain is real and the gap is closed. Nor should the suite's reviewers become a service for any pull request: 150–300 hours to enter a price war on one model vendor.

### 4.3 Security of agents and their tools

**Who pays.** [Snyk](https://sacra.com/research/snyk-at-326m-arr-growing-7-yoy/) at an estimated $326M ARR, growing only 7% (Sacra, Unverified). StepSecurity says [ARR grew more than fivefold](https://www.stepsecurity.io/blog/2026-mid-year-update-on-pace-for-our-biggest-year-yet) in each of two years, with no absolute figure, and sells an inventory of coding agents and tool servers at [$8 a device or $16 a developer](https://www.stepsecurity.io/pricing). Aikido sells a fixed-scope [penetration test for €3,500](https://www.aikido.dev/pricing), a report auditors already know, so it is no price guide for a new kind of record.

**Fit.** The suite has sandbox profiles and guard hooks, for Claude Code only. Selling security needs a track record, liability cover and constant research. No solo seller was found. **Not a direction.** Safe agent settings can be a line in a setup package.

### 4.4 Test and QA automation

[QA Wolf](https://www.qawolf.com/pricing) now starts at $50 a month; [Momentic](https://momentic.ai/pricing) charges $500 a month for teams, quotes users at [Notion, Quora and Retool](https://momentic.ai/customers), and now tests pull requests. QA Wolf's revenue, $15–20M in 2024, is a Sacra estimate seen only in a search summary (Unverified). Coding agents can write tests too, and CodeRabbit sells Verify beside its reviews. DevScene's browser tester runs inside a run. Competing would need hosted browsers and devices. **Not a direction.**

### 4.5 Cost and usage across agents

**Who pays.** [LLM Gateway](https://trustmrr.com/startup/llm-gateway), open source, shows $78,764 a month from 1,386 subscriptions (payment-synced; last updated 7 September 2026, when its key expired). It names two people as founders. This is the best small-team case here, but it earns by standing between the customer and the model and [charging 5% on credit](https://llmgateway.io/pricing), not by showing a dashboard.

**Why not.** Anthropic's reports now cover the main question. [ccusage](https://github.com/ccusage/ccusage) (19,951 stars) and [codeburn](https://github.com/getagentseal/codeburn) (12,137) are free. A gateway means hosting, payment risk and customers' prompts. Cost per *accepted* change across vendors may be a gap; it is not a product.

### 4.6 Context, memory and documents

[Context7](https://context7.com/plans) charges $10 a seat for private repositories; [Unblocked](https://www.getunblocked.com/pricing) charges $29. Both work with agents the buyer already uses. No revenue was found for either, so this is price evidence only. Paid context products sell connection to many sources, such as chat, tickets and code. RagScene reads a folder of documents, and today only with DevScene's configuration. This supports fork 05's small RagScene test as a way to get *users*, not income.

### 4.7 Workflow automation with agent steps (F2)

Sacra estimates n8n at [$100M ARR in April 2026](https://sacra.com/c/n8n/), and says more than 80% of its workflows involved AI agents by late 2025 (Unverified). Buyers pay for hundreds of connectors and hosting. On GitHub, [Agentic Workflows](https://github.com/github/gh-aw) is free, MIT-licensed, and runs Claude, Codex, Copilot and Gemini. GraphScene with automation nodes would be late to both. **Fork 05's answer stands: no nodes before outside users ask.** Building n8n workflows for clients is a separate service route and needs no nodes in GraphScene.

### 4.8 Ticket to pull request

Linear includes its agent platform on every plan and bills its coding agent by use. [Paradev](https://paradev.ai/pricing) charges $20–60 a user, mostly for cloud machines. Instify and Vibe Kanban (`SIL → §4.1`) are the cases closest to Studio as a board, and neither earned. **A board is a place to put a paid view, not the thing people pay for** (Inference).

### 4.9 Control and approval, and migration

- **Control.** The need to see what agents did is real. A Codex issue about losing the "[readable task audit trail](https://github.com/openai/codex/issues/28058)" has 142 thumbs-up and is open after six months. One commenter asks what to show "when a customer or auditor later asks 'what did the agent do on Tuesday'". But the platforms own the controls, and the one small seller with a price shows no revenue.
- **Migration.** AWS Transform does [Windows, mainframe and cloud migration free](https://aws.amazon.com/transform/pricing/) and charges for custom work. A small seller can offer this only as a project. DevScene could help deliver one; that is services again.

## 5. What to offer, and what to do with Studio

### The restated offer

> "We write down which agent-made changes may merge without a person, which need one, and which need two. Then we set that up in your repository: permissions, an independent review step, required checks, and who may change the agent's own settings. You keep the policy, the configuration, and a sample of recent changes checked against it."

- **Scope of the first offer:** one repository, GitHub, Claude Code. That is what the maintainer can show. Review may come from a bought tool, named in the quote. Other agents only after one is delivered.
- **DevScene** is optional, for teams that also want unattended runs.
- **The record** is the last line: a one-off sample, not software.
- **Price:** no comparable was found. Pricing notes are kept outside this repository.
- **Never sell "compliance".** The maintainer is not an auditor.

**Does the evidence support this wording?** Partly.
- *For the need:* Vanta, Fin and Amp each began with a risk policy. The relayed auditor asks for controls around the agent. Only **14%** in the survey have clear review standards, consistently applied.
- *For payment:* thin. I found four offers of this service or close to it: [ClaudeLog](https://claudelog.com/ai-enablement) (two-week readiness sprint, then a 6–8-week pilot), [SpotDev](https://www.spotdev.co.uk/services/ai-for-engineering-teams), which will "tier work by risk and turn your written policy into managed settings, permissions, hooks and pipeline checks" at a quoted fixed price, and two AWS Marketplace listings ([one](https://aws.amazon.com/marketplace/pp/prodview-t7c6czy57nrrk), [two](https://aws.amazon.com/marketplace/pp/prodview-hwmaxandvnx36)), both at custom prices. None showed a price or a named client for it on the pages read. **Sellers exist; payers are not shown.**
- *Against:* the three teams described in §4.1 did the work themselves. Claude Approvals and Unblocked turn a written policy into a file. That can shrink the job, or become the thing a client pays to have set up.

I adopt the wording because it asks about the need the sources show. It does not raise the odds.

### Testing it

Use the conversations fork 05 already plans. Ask what rule decides today whether an agent's change may merge, who wrote it, what it cost in time, and whether they would pay for help. Then quote a price.

| A handful of conversations can settle | They cannot settle |
|---|---|
| Whether the offer is understood | How many teams would buy |
| What people use now, and who owns the problem | A conversion rate, or the right price |
| Whether anyone signs at the quoted price; one signed client is real proof of one sale | Whether one wording beats another |
| Whether an auditor rejects the sample outright | Whether auditors in general accept it |
| The objections that keep coming back | That there is no demand, if everyone says no |

**Build nothing from interest alone.** Reopen the record as a product only if a client pays for it a second time. Reopen the queue only if several teams name a gap the three tools above leave.

### Studio

No direction for Studio passed. Keep its current purpose, a desktop app for DevScene runs, and connect it to real runs only as fork 05's Branch A says. Reading any agent's pull requests from GitHub would widen its audience, but today that means rebuilding what CodeRabbit and Linear include. F5 stays open: ask in each conversation what people cannot see today.

## 6. Does the full suite raise the chances?

This whole section is Inference, with low-to-moderate confidence. No source compares selling a suite with selling one piece of it.

**The case that it does**
- Vendors do widen over time: CodeRabbit went from review to security, testing and an agent of its own.
- A DevScene run knows the task, the plan and each finding. GitHub alone does not (§4.1).
- Public runs are proof of practice that slides are not.

**The case that it does not**
- CodeRabbit "started with code review, simply because it's the first bottleneck teams hit". The bundle came later.
- The suite asks for up to four decisions: Claude Code, DevScene, Studio, then payment (`05 → ### 3.2`). They are linked, not independent, and paid setup removes some, so no honest percentage can be put on them.
- It shrinks the field. In the survey 84% of organisations use Claude Code, but 50% also use Copilot and 40% Codex. DevScene is "Claude-bound today" (`README.md`).

**Answer.** It probably lowers the chances of the first sale, can help inside paid setup, where the maintainer does the adopting, and may raise what a later customer is worth. F6's expectation is not refuted, only unsupported for the first sale.

**Testing it both ways.** Splitting about 20 conversations between two openings cannot decide it: the likely result is no signed pilot, or one. So use one opening, the offer above. Then show the suite to everyone and write down whether it made them lean in or raise an objection. That gives reasons, not a score.

## 7. What this changes in fork 05

| Fork 05 says | Suggested revision |
|---|---|
| A paid setup pilot of DevScene is on sale | Sell the risk policy and controls for agents; DevScene optional |
| Studio's team view is the second question | Replace it with an open question: what can you not see or decide today about agents' changes? |
| 40 named teams that use Claude Code | Keep. Prefer those that also answer to auditors, and ask two or three auditors what they accept |
| Gate, dates, Branch B (RagScene) | No change |
| Odds | 40–60% for a first setup client in 24 months was set for a wider offer; nothing here raises it. The 5–12% for a paying Studio team was for the team view. **The change record has no estimate of its own**, and should not borrow that one |

Selling setup work reverses no earlier decision.

## Open questions

1. Does anyone pay for help with a risk policy for coding agents, and how much? Four sellers were found, and no buyer.
2. Are the small record sellers in §4.1 earning? Their pages do not say.
3. Will Vanta import AI review results, as its customer asked?
4. Will SOC 2 guidance name agents? A [Cloud Security Alliance note](https://labs.cloudsecurityalliance.org/research/csa-research-note-soc2-ai-controls-gap-20260830-csa-styled/) says that on 30 August 2026 the AICPA had no AI-specific criteria and auditors improvised. December was not checked.
5. Do Claude Approvals' limits (regulated settings, github.com only) leave enough buyers to matter?

## Fork verdict

I found nobody paying a small seller for a record of agent-made changes, and that decides this fork: no product direction here has payer evidence a newcomer could reach. Independent review does have payers, with CodeRabbit claiming $100M in yearly revenue, but price and bundling close it to a solo newcomer. The change record has been tried by small sellers with no visible uptake, and auditors mostly accept the records teams already have. The review queue already ships in three products. Both are dropped as builds. What remains is paid setup, now aimed at the need the sources show: a written risk policy for agents and the controls that enforce it. Others offer that service, but no buyer or price was found, so it is a question for conversations, not a finding. The full suite probably does not help the first sale. Confidence is high that review has payers and the queue is taken, moderate on dropping the record, and low that the restated offer will sell.

## Review response

**Must Fix**
1. Applied. §4.1 says what each company built; Funnel now counts against a separate product.
2. Applied. The thread is told with its limits; Amp added; the requester and the relayer are the same customer.
3. Applied in part. CodeAgent Ledger, EvidentTrail, Agentic Control Plane, notari, patchwork-audit and Gryph confirmed. Titan Gate left out: several repositories share the name.
4. Applied. Triage, Linear and Unblocked corrected, the 68% explained, the direction dropped.
5. Applied. It now opens §1 and the verdict; the area is rated weak.
6. Applied. Both figures, with what each measures.

**Should Fix**
1. Applied. The PDF is cited, with 325 completions and the 81%.
2. Applied, as a table of fields.
3. Applied; the attribution setting was checked in the profile.
4. Applied. Prototype and sellable are separated.
5. Applied. One agent, one forge.
6. Applied. The Aikido comparison is removed.
7. Applied. The 30% sum is gone and the section is labelled.
8. Applied. One opening, objections recorded.
9. Applied. No estimate is given for the record.
10. Applied.

**Nice to Have**
1. Applied. 2. Applied. 3. Applied: Whisper removed.
4. Applied in part. The detailed scripts are cut; the rest is the maintainer's choice.
