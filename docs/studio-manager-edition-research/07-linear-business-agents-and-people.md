# Studio manager edition research — Linear's business, its coding agents and its people metrics

**Who reads this:** the maintainer, deciding how a paid manager edition of Studio sits beside Linear, and the session that merges forks 05–07 into `README.md`. **It owns:** three questions. (1) How Linear makes money, and which of its moves a solo maintainer with a free DevScene could copy. (2) How Linear runs Claude Code and Codex inside its product, checked against Anthropic's current terms, and whether Studio's "no Claude in the app" decision should stand. (3) Which Linear features show per-person data to managers, what admins can restrict, and what Linear's line means for `02`'s EU design rules. **It does not own:** Linear's plans, gates, agent platform and API terms (`05`); vendors and add-ons on Linear, and the DevScene ↔ Linear surfaces (`06`); the monitoring law itself (`02`).

## How this was researched

Pages were retrieved on **2026-12-03** with web search and page fetches, each linked where cited. Linear's own pages came first (two "Now" posts by Saarinen, eight docs and developer pages, the DPA, the changelog), then Anthropic's (the [Claude Code legal page](https://code.claude.com/docs/en/legal-and-compliance), the [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview), the [Commercial Terms](https://www.anthropic.com/legal/commercial-terms) effective 2025-06-17, the Claude Marketplace). Secondary: a [Latent Space interview](https://latent.space/p/linear-scaling/) with Linear's COO Cristina Cordova (2026-11-19), Sacra, Enterprise DNA and a Compound Law note.

Read-only in this repository and Studio: `docs/scene-integration-layer-research/07-hosting-reconsidered.md → ## 5.` (SIL 07), `docs/paid-team-layer-research.md → ### F2` (PTL F2), and Studio's `research/product-startup-research/09-anthropic-terms-licensing.md` (Studio 09), `10-recommendation.md` (Studio 10) and `research/architecture-research/05-security-architecture.md` (Studio 05-sec).

Statement kinds as in `_linear_brief.md`: **Documented**, **Inference**, **Unverified**. **Lawyer** and **Anthropic** mark points only a lawyer or Anthropic can settle. Not legal advice.

**Pages that failed or said nothing.** `linear.app/docs/user-views` (404; its search excerpt is marked Unverified). `support.claude.com/en/articles/14554000`, offered as a linked-billing page, is a tips page. German and English searches ("Linear Betriebsrat", "Linear Mitbestimmung", "Linear Betriebsvereinbarung", Linear with works council, CSE or employee monitoring) found **no Linear material and no customer account**. The source post for "AI revenue grows about 500% a quarter" was not found. Quotes are as a fetch tool returned them.

**Correction to `05 → §6`.** `05` said delegated agent work "is attributed to the agent app user, not a person". Linear's developer docs say delegating "now sets it as the `delegate`, not the `assignee`, so humans maintain ownership while agents act on their behalf" ([developers/agents](https://linear.app/developers/agents), Documented). Delegated work keeps a human assignee.

---

## 1. How Linear makes money

### 1.1 The facts

| Point | Finding | Kind |
|---|---|---|
| Model until mid-2026 | "an entirely seat based business" until June 2026 (Cordova) | Unverified (interview) |
| Prices and gates | $10 / $16 a member a month, billed yearly. Insights on Business. Dashboards and SAML, SCIM and audit on Enterprise (`05 → §2`) | Documented in 05 |
| First revenue | "almost all of our 100 beta users converted to paid customers". Profitable "twelve months after launch", and ever since (Saarinen, 2025-02-21) | Documented |
| ARR and customers | ARR passed **$100M** in 2026, with **40,000+** paying companies and net revenue retention of **177%** (Saarinen, 2026-08-26) | Documented (company claims, unaudited) |
| Capital | $99M employee tender at a **$2.5B** valuation in August 2026. Linear is "cashflow positive" and holds more cash than it has raised. It declined a primary raise as dilution "without a clear reason" (same post) | Documented |
| Rounds | About $134M in four rounds, Sequoia then Accel; Series C $82M at $1.25B in June 2025 | Unverified (Sacra) |
| Team | "about a 170 people", about half the headcount of peers at its revenue. No SDRs. Sales is now "a very large percentage of the company". Enterprise push declared in 2025 | Unverified (interview) |
| Agents | Installed in 95% of paid workspaces. Their share of the work created rose from 3% to 50% in a year (2026-08-26 post) | Documented (company claim) |
| AI revenue and pricing | AI revenue grows "about 500% a quarter" (**Unverified**, summary of a post). New AI features launch as free betas, priced later; nothing free starts costing money (Cordova, Unverified) | Unverified |
| Margin on tokens | The docs bill tokens at "provider-published rates, with no markup, plus sandbox runtime", with sandboxes at $0.03125–$0.25 per 5 minutes ([AI credits](https://linear.app/docs/ai-credits)). The 2026-08-20 changelog moved to "a lower-cost pricing model" (search excerpt). Cordova, speaking on 2026-11-19, three months after that change: "we charge like a little bit on top of that" | **Sources conflict**, at the same time; open (OQ4) |

**What drives upgrades.** No source found says (searched: Linear's posts, Sacra, Latent Space, Every). **Inference** from `05 → §2`: Business sells private teams, Insights and SLAs; Enterprise sells security and Dashboards.

**Inference: the shape.** Product-led, profitable from year one, growing by seats inside paying companies, with sales added late. The usage-priced AI line earns on sandbox time at least, and on tokens too if the COO is right. About $590k of ARR per employee, inside the $500k–1M Saarinen suggested startups aim for.

### 1.2 What a solo maintainer can copy (Inference)

| Linear move | Copyable with a free DevScene? |
|---|---|
| A free tier whose first users convert by hand | **Yes.** `README.md → §8` step 3 (free keys, a stated later price) is the same move, smaller |
| Never charge for what was free; new features free in beta, priced with notice | **Yes.** It matches "DevScene stays free": price only the new manager view |
| Manager charts one tier above the working tool | **Yes.** That is the edition: the working tool free, the overview paid (`README.md → §4`, option A) |
| Bill people, not agents | **Yes.** Linear does not bill agents (`05 → §4.1`). The edition counts developers who start runs, never runs (`README.md → §5`; R4.3) |
| Account expansion, enterprise sales, usage-priced compute | **No.** Expansion needs teams on DevScene, which unpromoted adoption lacks (SIL R3.7). `01 → §6` rules out a sales-led motion for one person. Selling compute needs hosting, and DevScene runs on the adopter's runner; per-run pricing is out (R4.3) |

**What it points to for the edition (Inference).** Linear confirms `README.md`'s line: the free tool spreads bottom-up; the paid layer is what a manager needs. There are two price anchors: Linear's $10–16 a member for the tracker and its charts (`05 → §7`), and analytics tools' $9–59 a developer on top of a tracker (`01 → §2.1`); no source shows which a lead uses (`06` OQ7). Nothing in Linear's story suggests the edition can sell before the free tool has teams.

---

## 2. How Linear runs coding agents, against Anthropic's terms

### 2.1 Studio's position, and what it rests on

Studio's app runs no Claude session and handles no credentials. That rests on three separate decisions (Documented in Studio's files):
- **Terms.** No Claude sign-in UI, no token capture, no bundling or proxying (Studio 09 → `### F3`; Studio 10, item 10), on the legal page's reading in SIL 07 → `## 5.` and PTL F2. SIL 07 narrowed PTL F2: what the terms forbid is bundled usage for anything that runs Claude Code.
- **Security.** "Child-environment allowlist; never spawn `claude`" (Studio 10, item 3, from Studio 08 §3.2). It is enforced by a closed `KnownExe` union that excludes `claude`, plus a CI grep (Studio 05-sec, rows 3 and 10).
- **Product.** "Embed an interactive Claude chat" is on the never list as "already an Issue #1 decision" (Studio 09 F3, item 7).

### 2.2 Where and how Linear runs them

- **Where.** In Linear's cloud, "a secure cloud environment", with one repository per environment and GitHub only. Not in the desktop app or on the user's machine ([cloud coding agent](https://linear.app/docs/linear-cloud-coding-agent); `05 → §4.2`, Documented).
- **Harness.** The agent "turns issues into draft pull requests using Claude Code or Codex". The page bills "Model usage for Claude Code coding sessions" to a linked organisation (same page, Documented). The default model is GPT-6 Sol; Claude models are an admin choice (`05 → §4.2`). Whether Linear runs the CLI or the Agent SDK, which "runs the Claude Code binary", is not stated (Unverified).

**Credential routes Linear offers** (Documented, from the cloud-coding-agent page unless marked):

| Route | Who pays tokens | Members sign in? |
|---|---|---|
| **L1. Default: Linear credits** | Linear pays the provider. The customer buys prepaid credits from Linear by card ([AI credits](https://linear.app/docs/ai-credits)) | No: "Members don't need to enter their own API keys or sign in to the provider" |
| **L2. Linked Claude organisation** | Anthropic bills the customer's own Claude organisation. It "must be billed directly by Anthropic, not through AWS, Google Cloud, or Azure". "Linked billing (beta)" draws on "an existing Anthropic commitment or pay as you go" ([Marketplace listing](https://claude.com/marketplace/agents-products/linear)) | No |
| **L3. Bring your own key (BYOK)** | "Your provider bills you directly for model usage" | No; an admin stores the key in Linear |
| **L4. Bedrock, or a custom endpoint on the Messages API** | The cloud provider | No |
| **L5. A member's own Claude subscription** | — | **Not offered** (not mentioned) |

In every route, "Linear still bills for the cloud environment" (same page). The AI credits page adds: "Sandbox runtime still uses Linear AI credits".

**Partnership.** No page found states a partnership or approval with Anthropic or OpenAI. Linear is listed in Anthropic's Claude Marketplace (launched 2026-09-23; agent products join by application, [blog](https://claude.com/blog/claude-marketplace), which names neither Linear nor linked billing). The listing says "Providers are responsible for their product descriptions" (Documented).

### 2.3 Each route against the terms

The legal page (Documented):
- Running Claude Code in a product "(e.g. in hosted sandboxes or other agent infrastructure)" needs the Commercial Terms, an unmodified binary, and: "Customers may not pay for, resell, or intermediate Claude usage on their end users' behalf. Each end user must authenticate with their own Anthropic API key, Claude subscription plan credentials, or 3P inference provider credential". All of it is qualified by "Unless we've mutually agreed otherwise".
- Third-party developers may not "offer Claude.ai login into their own applications" or "collect, store, or intermediate Claude.ai credentials or session tokens".
- Nor do the rules "prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code".

The Commercial Terms bar reselling "except as expressly approved by Anthropic" (§D.4(a)); the Agent SDK bars claude.ai login "Unless previously approved" (Documented).

| Route | Reading | Open to a solo vendor? |
|---|---|---|
| **L1** with Claude models | Linear runs Claude Code and pays for the usage, recharging it as credits. In the plain words that is paying "on their end users' behalf", so it holds only under "mutually agreed otherwise" (**Inference; Anthropic**). Being an API customer under §A.1 does not help, because the Claude Code condition applies whatever the API status | **No**, not without a written agreement with Anthropic |
| **L2** | Anthropic bills the customer's own organisation, through Anthropic's own linked-billing mechanism | **Open question.** Only Linear's listing documents linked billing; who can offer it is unknown (**Anthropic**) |
| **L3, L4** | The customer's own key or cloud credential, billed to the customer. Within the published conditions | **Yes, in terms.** As Linear runs it, though, it means a hosted sandbox holding customers' keys: hosting, the processor role, key custody (SIL 07 `### 4.2`) |
| **L5** | The terms **permit** an end user's own subscription sign-in to the unmodified binary, even where a platform hosts it. Linear's omission is a product choice. What is barred is the vendor offering Claude.ai login or handling the tokens | Yes, in terms, if sign-in goes through Anthropic's own flow; Studio 09's question (a) applies |

**Inference.** Linear's simplest route, L1 with Claude, is the one the published terms forbid without an agreement; its other routes follow the published rules.

### 2.4 What this means for Studio (Inference)

- **(a) On the terms, Studio's line is already right, and the terms allow more than Studio uses.** The user's own unmodified `claude` may run on the user's own API key, cloud credential or subscription. The subscription carve-out above is what DevScene itself relies on (Studio 09 TL;DR). The app must never offer sign-in, touch tokens or pay for usage. Studio 09's open question (a) remains: does "Developers … should use API key authentication" reach a tool that spawns the stock CLI? (**Anthropic**). Linear does not settle it, since Linear offers no subscription route.
- **Closed to a solo vendor without Anthropic:** L1 (paying for usage) and any Claude.ai login offered by the app. L2 is open as a question, not closed.
- **(b) The broader ban is not a terms decision.** "Never spawn `claude`" is a security invariant, and "no embedded chat" is an Issue #1 product decision (§2.1). Nothing found here reopens them. An in-app agent would need both reversed, with Studio 08's security case answered.
- **So Studio's decision stands.** Its breadth comes from security and product choices, not the terms; Studio's docs should cite those as the reason the app never runs `claude`. For the manager edition, which makes no Claude call (`README.md → §3`), nothing changes.

---

## 3. Linear's per-person data and the EU law

### 3.1 What a manager can see per person

| Feature | Per-person? | Plan, access | Source |
|---|---|---|---|
| **Insights** | Slice or segment by "any property", the example being issue count by **Assignee**; CSV export | Business+. Links "can be viewed by anyone else in your workspace" | [Insights](https://linear.app/docs/insights), Documented |
| **Dashboards** | Insights across teams on one page | Enterprise | `05 → §3` |
| **Custom views** | Group by assignee to see "how remaining work is spread across people" | All | user-views search excerpt, **Unverified** (page 404) |
| **Cycle graph and capacity** | Team level only | All | [cycles](https://linear.app/docs/use-cycles), Documented |
| **Delegated agent work** | Delegation sets `delegate`; the human stays **assignee** | Business+ for Insights | [developers/agents](https://linear.app/developers/agents); `05 → §4.4` |
| **AI credit usage explorer** | Spend "by team, feature, user, or loop"; spend limits per user | Billing admins and owners | `05 → §3` (changelog 2026-10-08) |
| **Audit log** | Each event with actor, IP and country | Enterprise; owners only; 90 days | [audit log](https://linear.app/docs/audit-log), Documented |

**Controls.** No documented setting turns Insights off, hides individuals, sets a minimum group size or blocks slicing by assignee (documented absence). The controls found are plan gates, private teams, guest limits on credits and the owner-only audit log.

### 3.2 DPA, works councils and customers

- **DPA.** "Customer employees" are a listed category of data subjects. The DPA says nothing on employee monitoring, works councils or works agreements. Linear is an independent controller for usage data, "including activity logs" (§8) ([DPA](https://linear.app/dpa), Documented).
- **No Linear guidance** was found on works councils, BetrVG §87(1) no. 6, ArbVG, a French CSE or Romanian consultation.
- **One law-firm note.** Compound Law (Berlin, 2026-01-29) says the Betriebsrat "may have co-determination rights under §87 BetrVG" over Linear AI. It advises: "Engage your works council early" (secondary, general guidance).
- **Customers.** Linear names Zalando (Germany) among its customers (`05 → §6`). **No account was found** of whether or how any German or Austrian customer agreed Linear with its works council.

### 3.3 What it means for DevScene (Inference)

- **Linear sells charts that can show individuals, with no works-council mode and no guidance.** For a general tool the duties fall on the customer that introduces it (`02 → §1`). Whether works councils accepted Linear as it is, or restricted it, is **unknown**.
- **That says little about the edition.** A tracker's per-person view is a side effect; an oversight view's would be its purpose (BAG 1 ABR 46/15, `02 → §4`). The comparators are the analytics vendors in `02 → §6`. DX ships an anonymity threshold (3), de-identification for works-council agreements, and an IC-metrics switch that only DX support can re-enable, which is a lock. Swarmia ships a per-person Developer Overview that the vendor switches off on request.
- **Linear adds exposure.** Delegated work keeps a human assignee, so any DevScene figure joined to a Linear issue becomes per-person in Insights. `06 → §3.3`'s rule is stronger for it: never write success rates or costs into Linear fields or labels.
- **The policy lock: rule 4 as written is enough to start.** Rule 4 already allows "a signed file **or** … a protected file in a repository whose changes the works council can see" (`02 → §7`); this fork adds nothing to it. Ship the protected-repository option first and add signing only if a works council asks. The repository must truly be protected to meet "a policy the manager cannot edit" (`02 → §6`; **Lawyer**; works-council test, `02` OQ5).
- **Follow `02`'s line, not Linear's.** A works-council pack stays a differentiator; neither Linear nor the vendors in `02 → §6` publish one.

---

## Review response

| Finding | What was done |
|---|---|
| MF1: subscription carve-out omitted; Studio's ban also rests on security and Issue #1 | Quoted the carve-out in §2.3. L5 now reads "permitted; Linear's omission is a product choice". Dropped "Linear confirms it". §2.1 now lists the three grounds (terms; Studio 10 item 3 and 05-sec rows 3 and 10; Issue #1). §2.4 is in two parts, (a) terms and (b) security and product. Verdict changed from "narrow" to "stands; reword its stated reason" |
| MF2: policy-lock argument | Dropped "buyers accept a tool with no lock" and OQ7's premise. §3.3 states that rule 4 already allows a protected repository file and recommends shipping that option first, as Inference with **Lawyer** and the works-council test. DX's support-only re-enable is named as a lock. Verdict changed |
| SF1: markup conflict | Removed "predating". The interview (2026-11-19) postdates the August change; the conflict is left open in §1.1, the shape paragraph and the verdict |
| SF2: harness Documented; default model | Quoted "using Claude Code or Codex" and the linked-organisation billing line as Documented. L1 is now "with Claude models"; the §A.1 escape removed; GPT-6 Sol noted as the default |
| SF3: Swarmia | Corrected: DX ships the threshold, de-identification and lock; Swarmia offers a vendor-side off switch |
| SF4: price anchor | Both anchors named ($10–16 tracker seat, $9–59 analytics); "must sit well below" removed |
| SF5: linked billing | Now an open question in §2.4 as in §2.3 |
| NtH1: attributions | "Linear still bills…" moved to the cloud-coding-agent page; AI credits page quoted separately; explorer access is "Billing admins and owners" |
| NtH2: $500k–1M | Reworded as advice to startups, not Linear's own target |
| NtH3: length | §1.2 table merged, §3.3 shortened, OQ7 rewritten |

## Open questions

1. Does Linear hold a written agreement with Anthropic that permits its default route on Claude models (Linear pays for Claude Code usage)? Is it tied to the Marketplace listing? **Who:** Anthropic partnerships; Linear.
2. Does "Developers … should use API key authentication" reach a desktop tool that spawns the user's own unmodified CLI on the user's subscription (Studio 09's item (a))? **Who:** Anthropic sales, via Studio 09's draft email (**Anthropic**).
3. Who may offer Anthropic's linked billing, and can a solo vendor join the Claude Marketplace? **Who:** Anthropic's marketplace-partners application.
4. Does Linear add a margin on tokens today? The docs say "no markup"; the COO said "a little bit on top" in November 2026. **Who:** the billing page in a test workspace; Linear sales.
5. Which gated feature drives upgrades to Business and to Enterprise? **Who:** Linear (not published); interviews with Linear admins.
6. Can a Linear admin restrict Insights or slicing by Assignee? Have German or Austrian customers' works agreements limited it? **Who:** a Business test workspace; a German Linear customer's works council (**Lawyer** for the agreement).
7. Is a protected repository policy file (rule 4's second option) enough for a works council, or will it ask for signing or a vendor-side lock like DX's? **Who:** a pilot customer's works council; **Lawyer** (German labour law).

## Fork verdict

Linear is a profitable, product-led seat business claiming $100M ARR from about 170 people and 177% net retention, with a late, small enterprise sales team and, since June 2026, a usage-priced AI line whose token margin its docs and its COO describe differently. A solo maintainer can copy its cheap moves (a free working tool, never charging for what was free, manager charts one tier up, billing people rather than agents or runs), not its expansion revenue, enterprise sales or compute margin. Linear runs Claude Code in its own cloud; its default route on Claude models, where Linear pays and members never sign in, needs Anthropic's "mutually agreed otherwise" (**Anthropic**), while its other routes, and the end user's own subscription sign-in it does not offer, follow the published terms. Studio's decision stands: its terms side already matches those routes, and its ban on running `claude` rests on Studio's security architecture and Issue #1, which this fork does not reopen. Linear shows per-person Insights to the whole workspace with no works-council mode, and delegated work keeps a human assignee, so DevScene figures must never be written into Linear. Linear is no model for an analytics product, so the edition follows `02` and ships rule 4's protected-repository policy file first. Confidence: high on Linear's documented routes, the terms text and Insights; medium on revenue, team and margin; low on whether Linear has an Anthropic agreement and on how German customers handled Linear.
