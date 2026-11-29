# Scene integration layer research — acquisition

**Who reads this:** the maintainer weighing whether an acquisition of DevScene or the whole Scene suite is a goal worth planning for (R3.5), and the writer of the round 3 synthesis. **It owns:** how and when open-source developer tools and AI-agent tooling were bought or acqui-hired in 2023–2026, at what reported sizes; what buyers look for; what the suite would have to show for a buyer to want it, and what it lacks today; how each route in forks 03–08 helps or hurts acquirability; whether acquisition is a goal or a by-product, and the stop signal. **It does not own:** licence mechanics and relicensing (forks 04 and 11), the suite as built (fork 06), hosting (fork 07), services (fork 08), market demand (fork 10). It cites fork 03 for HashiCorp / IBM and the large relicensings rather than redoing them.

## How this was researched

- **Date and route.** A supervised session on 2026-11-29, the retrieval date for every URL below. Web searches, then fetches of primary pages: the acquirer's or the acquired project's own announcement, an SEC filing, a marketplace's own report, a buyer's own criteria page. Star, fork and licence counts were read from the GitHub API on the same day, so they are **today's counts, not the counts at the time of each deal**. This repository was read with `git log`, `gh api` and the npm downloads API.
- **Pages that refused automated fetches:** Axios, The New Stack; two Black Duck and Gibson Dunn PDFs arrived as unreadable binaries. Claims resting only on those, or only on a search-result summary of a press article, are marked **Unverified**.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it, linked), **Inference** (this fork's conclusion), **Unverified** (only secondary sources, no fetched source, or sources disagree). A price with no source is not written. **Most deals below disclose no price at all**; that absence is itself a finding.
- **Searched with no usable result:** a solo-maintainer open-source AI-agent harness sold for a disclosed price; any source tying GitHub stars to an acquisition price; an Acquire.com listing of an open-source developer tool with a disclosed multiple; GitHub, GitLab or JetBrains buying a small coding-agent tool in 2025–2026 (one search, nothing found). A review search for solo Claude Code plugin sales found only viral plugins with no sale (claude-mem, about 46K stars in two days; **Unverified**, [secondary](https://cryptobriefing.com/claude-mem-permanent-memory-46k-stars/)).

---

## 1. How and when these acquisitions happen

### 1.1 Strategic buys of open source the buyer's product already depends on

| Deal (date) | What was bought | At the time | Price | Licence after |
|---|---|---|---|---|
| Anthropic ← Bun (2025-12-02) | JavaScript runtime, bundler, package manager | "$0 in revenue"; raised $26M; 14 people after its Series A, not stated at the deal; "7.2 million monthly downloads"; "Claude Code ships as a Bun executable" (Documented, [Bun](https://bun.com/blog/bun-joins-anthropic)) | Not disclosed ([Anthropic](https://www.anthropic.com/news/anthropic-acquires-bun-as-claude-code-reaches-usd1b-milestone)) | MIT, unchanged (Bun) |
| OpenAI ← Astral (announced 2026-03-19) | uv, Ruff, ty | "used by millions of Python developers"; team joins Codex; closing subject to regulatory approval (Documented, [OpenAI](https://openai.com/index/openai-to-acquire-astral)) | Not disclosed | Stays open source (OpenAI); `astral-sh/uv` is Apache-2.0, 92,702 stars today (GitHub API) |
| Anthropic ← Stainless (2026-05-18) | SDK and MCP-server generator | Founded 2022; "hundreds of companies"; generated every official Anthropic SDK (Documented, [Anthropic](https://www.anthropic.com/news/anthropic-acquires-stainless)) | "More than $300 million" (**Unverified**, press via search only) | Proprietary service; reported to shut on 2026-09-01 for other customers (**Unverified**) |
| ClickHouse ← Langfuse (2026-01-16) | LLM observability, already built on ClickHouse | Founders "didn't plan to sell"; had Series A term sheets; "thousands of teams" (Documented, [Langfuse](https://langfuse.com/blog/joining-clickhouse)) | Not disclosed | "No planned changes to licensing" (Langfuse) |
| Anaconda ← Kilo Code (2026-07-15) | Open-source agentic coding platform | "more than 3 million developers"; "zero to over 3 million developers in sixteen months" (Documented, [Anaconda](https://anaconda.com/press/anaconda-acquires-kilo-code)); MIT, 28,153 stars today (GitHub API) | Not disclosed | No licence change announced; MIT today (GitHub API) |

**Inference.** The buyer already depended on the project: Claude Code ships on Bun, Langfuse stores in ClickHouse, Stainless wrote Anthropic's SDKs. Revenue was not the reason in Bun's case. Every project stayed permissive; buyers paid for the team, roadmap and brand, not exclusive code.

### 1.2 Acqui-hires: the team, not the product

| Deal (date) | Team | Product afterwards | Price |
|---|---|---|---|
| OpenAI ← Peter Steinberger of OpenClaw (2026-02-15) | "an obscure project named 'Clawdbot'" weeks earlier (Documented, [The Register](https://www.theregister.com/2026/02/16/open_ai_grabs_openclaw)); repository created 2025-11-24 (GitHub API); a one-person side project (**Unverified**, secondary only) | Moves to a foundation "that OpenAI will continue to support" (The Register); MIT, 395,425 stars today (GitHub API); "fastest-growing project in GitHub history" (**Unverified**, GitHub blog via search only) | Not disclosed |
| OpenAI ← Alex Codes (2025-09-05) | Three people, YC-backed, founded 2024 (Documented, [TechCrunch](https://techcrunch.com/2025/09/05/openai-hires-the-team-behind-xcode-coding-assistant-alex-codes)) | No new features; download ends 2025-10-01 (TechCrunch) | Not disclosed |
| Anthropic ← Humanloop team (2025-08-13) | Co-founders and "about a dozen engineers and researchers"; "did not acquire Humanloop's assets or its intellectual property"; $7.91M seed (Documented, [TechCrunch](https://techcrunch.com/2025/08/13/anthropic-nabs-humanloop-team-as-competition-for-enterprise-ai-talent-heats-up)) | Platform shut down | Not disclosed |
| Anthropic ← Mendral team (2026-07-21) | Ex-Docker, Dagger founders (**Unverified**, press); a Claude-powered "AI DevOps Engineer" for CI failures (Documented, [Mendral](https://mendral.com/blog/mendral-team-joins-anthropic)) | "We're winding down the hosted Mendral product" (Mendral) | Not disclosed |
| Snyk ← Invariant Labs (2025-06-24) | ETH Zurich spin-off; professors among the founders (Documented, [Snyk](https://snyk.io/news/snyk-acquires-invariant-labs-to-accelerate-agentic-ai-security-innovation)); about 10 employees (**Unverified**, press via search) | Absorbed into Snyk Labs | Not disclosed; `invariantlabs-ai/invariant` has 480 stars today (GitHub API) |
| Cursor ← Continue (June 2026; sources disagree on the day) | "Continue was acquired by Cursor"; the codebase "remains freely available as a foundation for others" (Documented, [continue.dev](https://continue.dev/)); Apache-2.0, 36,588 stars today | Hosted product ended, with a 2026-07-15 export deadline, and the repository set read-only (**Unverified**, secondary, e.g. [dev.to](https://dev.to/leobaniak/cursor-acquires-continue-and-gives-its-users-a-july-15-export-deadline-5dkn)); the GitHub API shows it not archived, last pushed 2026-11-28 | Not disclosed |
| Google ← Windsurf leaders; Cognition ← the rest (July 2025) | CEO, co-founder, research staff to Google; remaining staff, IP and brand to Cognition | Windsurf continues under Cognition | Google: about $2.4B for a non-exclusive licence plus hires (**Unverified**: Reuters and Bloomberg via search, not fetched) |

**Per-head prices** for acqui-hires ($1–2M per engineer, more for AI specialists) come only from blogs ([ValueAddVC](https://valueaddvc.com/blog/acqui-hire-deals-how-theyre-structured-and-what-founders-actually-get), [Startups.com](https://www.startups.com/lexicon/acqui-hire)): **Unverified**, not a threshold.

**Inference.** Every acqui-hire above but one was of a venture-backed team with credentials the buyer named (Docker, ETH, YC). The one case reported as solo, OpenClaw, followed an audience of hundreds of thousands of stars within months. It was a hire into the buyer's own roadmap, with the project handed to a foundation, not a sale of the project. The product usually stops (Alex Codes, Humanloop, Mendral, and reportedly Continue's hosted part). An acqui-hire is an exit for the person, and for the code mostly an end.

### 1.3 Buys driven by revenue or customers

| Deal | At the time | Price |
|---|---|---|
| Atlassian ← DX (agreed 2025-09-18) | Developer-productivity measurement; "over 350 enterprise clients", about 90% already Atlassian customers; under $5M venture funding raised (Documented, [TechCrunch](https://techcrunch.com/2025/09/18/atlassian-acquires-dx-a-developer-productivity-platform-for-1b)) | About $1B in cash and restricted stock (Documented, [SEC 8-K](https://www.sec.gov/Archives/edgar/data/1650372/000165037225000050/ex991pressreleasedatedsept.htm)) |
| IBM ← HashiCorp | $583.1M fiscal 2024 revenue, after the BSL switch | $6.4B enterprise value (Documented, `03 → §2.1`) |
| Cursor ← Supermaven (2024-11-12) | Founder previously co-founded Tabnine; $12M raised; "more than 35,000 developers" signed up (Documented, [TechCrunch](https://techcrunch.com/2024/11/12/anysphere-acquires-supermaven-to-beef-up-cursor)) | Undisclosed |
| Meta ← Conductor (reported 2026-11-04) | Runs several coding agents (Claude Code, Codex) in parallel workspaces, then review, PR and merge; $22M Series A in March 2026 (**Unverified**: [Dealroom](https://dealroom.co/news/169732-meta-buys-ai-coding-startup-conductor-to-speed-up-its-developer-tools), secondary; Axios refused) | Undisclosed |

**Inference.** DX is the closest revenue precedent to the suite's run-analytics and team layer. It measured whether engineering's AI spend pays off, it sold to enterprises already on the buyer's platform, and it raised little capital. Conductor is the closest product precedent to DevScene itself: an orchestrator of Claude Code and Codex sessions bought by a platform company. Both had a company, customers and funding behind them.

### 1.4 Small-software marketplaces

- **Acquire.com.** "In both 2024 and 2025, SaaS businesses sold at a median profit multiple of 3.9x"; confirmed SaaS profit multiples "averaged in the low-to-mid 4x range"; most profitable sellers reported margins of 50% or more; average time on market 81 days (Documented, [Acquire.com, Jan 2026](https://blog.acquire.com/acquire-com-biannual-acquisition-multiples-report-jan-2026/)). The report gives no revenue multiple for its own deals and no developer-tool category.
- **Tiny.** Looks for "$3 million to $50 million in annual profit" in "profitable businesses that people would miss" (Documented, [Tiny](https://tiny.com/resources/what-businesses-tiny-buys)).

**Inference.** Marketplace buyers price profit, not code or stars. A project with no revenue sells there for an asset price, if at all; a multiple of zero profit is zero.

### 1.5 When they happen

- **A platform race.** Most deals cluster in 2025–2026 among coding-agent vendors (Anthropic, OpenAI, Cursor, Cognition, Google, Meta); Claude Code reached $1B run-rate revenue six months after general availability (Documented, Anthropic, above). **Inference:** the window is set by buyers, not sellers.
- **Dependence.** The buyer already ships on it, stores in it, or generated its SDKs with it (1.1).
- **Overlap.** The target's customers already use the buyer (DX, about 90%).
- **Funding pressure.** "VC-backed startups tries to figure out monetization" was a phase Bun chose to skip (Bun). Langfuse sold with term sheets in hand. **Inference:** many sellers sold at a fundraising decision point. A bootstrapped solo project has no such forcing event.

---

## 2. What buyers look for

| Buyer type | What decides it | Evidence |
|---|---|---|
| **Platform buying load-bearing open source** | Its own product depends on it; users in millions or downloads in millions; a team that can keep it working | Bun, Astral, Kilo, Stainless (1.1) |
| **Platform buying a team** | Named credentials, shipping speed, an area the buyer is racing in; IP may be left behind | Humanloop ("did not acquire … IP"), Mendral, Invariant, Alex Codes (1.2) |
| **Strategic buyer of revenue** | Customers, preferably the buyer's own; revenue; a measured outcome the buyer can sell (DX: AI ROI) | DX (1.3) |
| **Marketplace / holding company** | Trailing profit, margins, time on market; profit "people would miss" | Acquire.com, Tiny (1.4) |

**Clean IP and licence.** Buyers audit open-source use in nearly every deal. Black Duck's 2026 M&A paper reports open source "in 98% of codebases and 100% of M&A transactions", licence conflicts "in 94% of transactions" and unpatched vulnerabilities in 97% (Documented, [Black Duck](https://www.blackduck.com/resources/white-papers/ma-open-source-audits.html)), from its own audits, which are not representative of all deals. Diligence also reviews code quality and security (Documented, [Black Duck](https://www.blackduck.com/blog/key-considerations-ma-due-diligence.html)). Chain of title is the central IP issue, and missing assignments are its most common defect (**Unverified**, law-firm and vendor summaries via search; the Gibson Dunn PDF did not render). Buyers now also ask targets to disclose the AI systems they use and to represent "the ownership and licensing of AI technologies" (Documented, [Foley Hoag, January 2026](https://foleyhoag.com/news-and-insights/publications/alerts-and-updates/2026/january/m-ai-ai-use-in-the-acquisition-context/)). That page does not address AI-generated code as such.

**Copyright in AI-written code.** The Supreme Court denied certiorari in *Thaler v. Perlmutter* on 2026-03-02, so the D.C. Circuit's human-authorship requirement stands. The Copyright Office's January 2025 report holds that "prompts essentially function as instructions that convey unprotectable ideas", and documenting the human contribution is advised (Documented, [Mayer Brown](https://www.mayerbrown.com/en/insights/publications/2026/03/supreme-court-denies-review-in-ai-authorship-case)). Fork 11 (`11-relicensing-and-past-decisions.md` → `### 2.2 AI-generated code and ownership`) covers the law, the EU position and Anthropic's output terms in depth.

**Stars.** No source found ties stars to a price. Stars ranged from 480 (Invariant, bought for its team) to 395,425 (OpenClaw, whose creator was hired, not bought) (GitHub API, today). **Inference:** stars matter only as a proxy for the users or dependence in rows 1 and 3.

**Defensibility.** Permissive open source was no obstacle in 1.1: the buyer took the people and the brand, and the code stayed forkable. **Inference:** what a buyer cannot fork is the team, the customers and the name. Code anyone may copy is worth what it would cost the buyer to rebuild it, less what it costs to absorb.

---

## 3. What the suite would have to show, and what it shows today

Thresholds are given only where a source states one.

| Criterion | What a buyer of that type had or required | DevScene and the suite today |
|---|---|---|
| Users / downloads | Millions in each strategic open-source buy (Bun 7.2M monthly downloads; Kilo 3M developers) | 596 npm downloads of `devscene`, CI restores included, in about 16 days: the package was first published on 2026-11-13 (`npm view devscene time`; [npm API](https://api.npmjs.org/downloads/point/last-month/devscene)); Python packages unpublished (`05`) |
| Stars | No threshold found (480 to 395,425) | 2 stars, 2 forks, both under an old name, `autonomous-sdlc-harness`; Studio repository 0 stars, and it holds only research documents under `docs/`, no code and no licence file (GitHub API tree) |
| Dependence by a buyer | The buyer's product ships on it (Bun) | None found. DevScene depends on Claude Code ("an autonomous software-delivery harness for Claude Code", `README.md:3`), not the other way round |
| Revenue / profit | Tiny: $3M–$50M annual profit; marketplace median 3.9× profit; DX: 350+ enterprise clients | No revenue on record (Inference: none of forks 01–05 or `docs/paid-team-layer-research.md` reports any); a `FUNDING.yml` |
| Team | Credentialed teams of 3 to about a dozen; one case reported as solo, after a viral audience | One maintainer, 308 of 308 commits (`git log`) |
| Clean IP chain | Audit of open-source use; assignments complete | **Uncertain.** One contributor of record: 308 of 308 commits, no Co-Authored-By trailers (`git log`); inbound contributions under Apache-2.0 §5 (`CONTRIBUTING.md:9`). But the harness develops itself (`CONTRIBUTING.md:5`; 180 task prompts in `harness-runs/task_prompts/`), so much of the code is agent-written under the maintainer's identity. Anthropic's Commercial Terms say the Customer "owns its Outputs" ([Anthropic](https://www.anthropic.com/legal/commercial-terms)). That settles who holds any rights, not whether copyright exists (fork 11). How much is protectable is unsettled (Inference; lawyer). Also: `docs-retrieval-service` depends on `psycopg`, LGPL-3.0-only ([PyPI](https://pypi.org/pypi/psycopg/json)), in an opt-in backend (a lawyer's call); none of the three Python packages has a `license` field or `LICENSE` (`04 → §1`), while `cli/package.json:5` declares Apache-2.0; no registered trademark (`04 → §2.2`) |
| Strategic fit | An area the buyer is racing in | **Fits the race on paper.** Claude Code orchestration (Conductor's ground), CI-failure agents (Mendral's), developer-productivity measurement (DX's) |
| Age | Kilo: 16 months to 3M developers; OpenClaw: weeks to a hire | First commit 2026-09-09 (`git log`), under three months |

**Inference, what is missing.** In order of how far each blocks a deal:
1. **Users.** Without users there is no row in §2 that applies. Each precedent showed either a buyer depending on it or a user base in the hundreds of thousands to millions.
2. **Revenue,** for any buyer but a platform. The marketplace and holding-company routes price trailing profit, of which there is none.
3. **A team.** A solo maintainer fits only the acqui-hire row. The one precedent reported as solo was a hire on the back of the fastest star growth GitHub has recorded (Unverified, both as to "solo" and "fastest").
4. **Platform risk.** The best-fitting buyer, Anthropic, also owns the platform DevScene runs on. Its acqui-hires (Humanloop, Mendral) closed the product. **Inference:** a coding-agent platform can also build the feature itself, the alternative to buying that every row in §1 faced.

**Inference.** The single-contributor record means no outside assignments to collect, but it is not a clean asset. AI-use diligence (§2) would ask how the code was written, and the answer is "largely by agents". That weakens title to the code, though not to the name, the plans and prompts, or the know-how. It cuts both ways. Thin copyright lowers the value of code anyone may already fork (§2, Defensibility). And it matters least in an acqui-hire, the only row a solo maintainer fits: Anthropic took Humanloop's team without its IP.

### 3.1 The suite as built (R3.1, R3.2)

Fork 06 (`06-suite-as-built.md`) describes each package as built; here, only what each buyer type would see.

| Buyer type | What a built suite would offer it | What it would still need | Nearest precedent |
|---|---|---|---|
| Platform buying load-bearing open source | GraphScene and RagScene as libraries; DevScene as a Claude Code plugin | A buyer's product shipping on it; millions of users | Bun, Kilo |
| Platform buying a team | One maintainer who built a whole suite, orchestrator to desktop app | A buyer racing here, and contact | Conductor, Mendral |
| Strategic buyer of revenue | **The DX shape.** Run analytics plus the team layer (budgets, approvals, audit, cross-repository and cross-member analytics) measure what teams' agent spend delivers, which is the AI-ROI outcome Atlassian bought DX for | Paying enterprise customers, ideally on the buyer's platform. DX had 350+ |
| Marketplace / holding company | Nothing new | Trailing profit |
| Agent-builder buyers (R3.2) | Fork 06 → `## 5.`: "a configurable harness with a fixed process, not an agent builder"; builders earn by hosting or governance. As one, DevScene would sit beside Kilo, Conductor and n8n | Users; a builder is a category, not a buyer criterion |

**What a built suite adds to diligence.** Each of these is a cost to the buyer, not a gain (Inference):
- **A larger open-source and AI-use audit:** six packages in two languages, almost all agent-written.
- **Studio's licence:** none today; built, it needs an open-source one for SignPath (`_brief.md` → settled framing).
- **Security and data,** if anything is hosted (fork 07): customer data, GDPR, and the vulnerabilities Black Duck finds in 97% of audited deals.

**Does the verdict change?** Partly. A built suite fits the strategic-revenue row in shape: the DX analogue is real, and that row's price is set by customers, not by the buyer's dependence. But users or revenue carried every precedent, not completeness. A built suite with no customers is a larger audit at the same zero. It raises the ceiling of an exit if team customers come, and does not make one likelier before they do (Inference).

---

## 4. Each route and acquirability

Routes as forks 03–08 frame them. "Helps" means it moves a criterion in §3 that a buyer type in §2 prices.

| Route | Effect on acquirability | Why (Inference unless cited) |
|---|---|---|
| **All permissive, free (status quo, outcome 11)** | Neutral to helpful for a platform or acqui-hire buyer; no value to a marketplace buyer | Every strategic buy in 1.1 was permissive and stayed so. It maximises adoption, the criterion that matters most, but leaves no exclusive asset: the price is for the people and the name |
| **Sponsorship** | Neutral | Pocket money on the evidence (`03 → §3.1`); not revenue a buyer prices |
| **Source-available or relicensed future versions (outcome 10; fork 11)** | Helps only if it produces revenue; costs adoption | HashiCorp's price was carried by $583.1M revenue, not its BSL (`03 → §2.1`). One contributor of record makes relicensing possible (`04 → §1`), but a restrictive licence over agent-written code is weaker (fork 11). With no revenue behind it, it buys nothing and costs goodwill (`03`) |
| **Governance team layer, EE licence (option 1)** | Helps, if it sells | The DX shape at small scale: customers plus a measured outcome. Its open seams let a buyer rebuild it (`05 → §3.1`), so the customers are what is bought |
| **Private delivery (option 4)** | Mildly helps a revenue buyer | Proprietary code with paying licensees is an asset only the owner can sell; customer contracts must be assignable (a lawyer's point) |
| **Hosting (fork 07)** | Helps most for revenue and marketplace buyers; adds diligence load | Recurring revenue is what Acquire.com's multiples price; customer data, GDPR and security enter diligence |
| **Services (fork 08; PTL option C)** | Little or none as a sale; helps an acqui-hire indirectly | Revenue bound to the founder's time transfers only with the founder. Tiny owns Metalab, a "Digital product studio", but buys at $3M+ profit (Tiny). Clients do show adoption |
| **Closed bridge (option 2)** | Hurts | Ruled out as framed (`README.md → §4.3`); it would also cut the free use that is the adoption path |

**Inference.** No licence choice substitutes for users or revenue. Permissive licensing helps reach users and does not block a strategic buyer; paid routes help only as far as they produce trailing revenue. A CLA or assignment keeps the single-contributor record once outsiders contribute: Apache-2.0 §5 licenses contributions but does not assign them. Because restrictive licences rest on copyright, which is thin over agent-written code (fork 11 → `### 2.2`), the uncertain title in §3 weighs most against the relicensing and EE routes.

---

## 5. Goal or by-product, and the stop signal

**Evidence.** No case found had a seller plan for acquisition and get it with no users or revenue. Langfuse "didn't plan to sell" (Langfuse). Bun had planned a hosting product (Bun). OpenClaw had been "an obscure project" weeks earlier (The Register). Each deal followed adoption by the buyer or by millions of users, or customers.

**Inference.** Acquisition is a by-product of adoption or revenue, not a route to either. It costs nothing extra to stay acquirable:
- keep the single-contributor record, and from now on document the human contribution to agent-written code (plans, reviews, edits), as Mayer Brown advises (§2);
- add licence metadata to each package (`README.md → §8`, step 3);
- decide on the trademark;
- put a CLA or assignment in place before the first outside contribution is merged;
- keep diligence-ready records of licences and dependencies.

Building features to attract a buyer has no precedent; it is the same work as building for users. Nothing in the evidence makes acquisition a revenue plan for the next year.

**Stop signal.** Acquisition needs no separate effort, so no separate stop. It should not count as a reason to keep investing once the adoption or revenue routes hit their own stops (forks 08 and 10). A concrete check:
- **Unsolicited contact.** By the point the maintainer would stop on other grounds, no buyer or broker has made contact. Buyers found dependent projects themselves.
- **Usage.** The usage criterion in §3 has not moved an order of magnitude. Measure it from the 16-day baseline, not a 30-day one. No usage threshold is sourced, so the maintainer must set one.

If either holds, drop acquisition from the plan's reasons. The acqui-hire variant is weighed the same way: it is an exit for the person, and the product usually closes. The only case reported as solo needed a viral audience first.

---

## Open questions

1. **Prices.** Nearly every deal is undisclosed; a paid M&A database or a broker could give sub-$10M ranges. Maintainer, if acquisition stays on the table.
2. **Continue's terms,** and whether the repository was ever read-only. Check Cursor's own post.
3. **Conductor:** size, users and price, from Axios or Meta directly. The nearest product precedent to DevScene.
4. **Studio's licence.** The repository holds no code and no licence file yet. The built Studio needs an open-source licence for SignPath. Maintainer.
5. **AI authorship and title.** How much agent-written code is protectable (US, EU); what a buyer's AI representations would require; whether documenting human contribution is worth its cost. Lawyer; background in fork 11.
6. **CLA or assignment** before the first outside contribution, and the `psycopg` LGPL point for the opt-in backend. Lawyer.
7. **Usage threshold.** What usage level the maintainer will treat as "moved an order of magnitude" for the stop signal. No source gives one.
8. **Platform risk.** Whether Anthropic's own roadmap (subagents, hooks, Claude Platform) is converging on what DevScene does. That bears on buy-versus-build and on adoption alike. Fork 10.

## Fork verdict

The precedents form four shapes:
- platforms buying open source their product already runs on (Bun, Astral, Stainless, Langfuse);
- platforms acqui-hiring credentialed teams, usually closing the product (Humanloop, Mendral, Alex Codes, Invariant);
- strategic buyers paying for customers and revenue (DX at about $1B, HashiCorp);
- marketplaces paying about 3.9× trailing profit.

DevScene meets none of their entry conditions today: 2 stars, 596 npm downloads in its first 16 days, no revenue, one maintainer, under three months old. Its IP position is uncertain, not clean: one contributor of record, but largely agent-written code whose copyright is unsettled. That matters least for an acqui-hire and most for any route selling code under a restrictive licence. Judged as built (R3.1), run analytics plus the team layer has DX's shape, which raises an exit's ceiling if paying teams come but adds audit load and does not make a sale likelier before they do. Strategic fit exists on paper (Conductor, Mendral), but users or revenue carried every deal, and the likeliest buyer owns the platform and can build instead. Acquisition is therefore not a goal to plan or spend on. It is a by-product of the adoption or revenue routes, and it should be dropped as a reason to continue when they stop. Confidence: moderate to high on the market's shape; moderate on the AI-authorship point, which is unsettled law; low on prices and thresholds, which almost no deal discloses.

## Review response

Review: `reviews/09-acquisition.md` (FAIL). Each claim was re-checked before it was applied.

| Finding | Result |
|---|---|
| MF1, single-author chain treated as clean | **Applied.** Checked `CONTRIBUTING.md:5`, 180 task prompts, 0 Co-Authored-By trailers, the *Thaler* cert denial of 2026-03-02 (Mayer Brown) and Anthropic's "owns its Outputs" clause. §3's row is regraded to Uncertain; §2, §3's follow-up, §4, §5, OQ5 and the verdict carry it. Fork 11 is cited for the law, not duplicated. Foley Hoag supports AI-use diligence in general, not AI-generated code specifically, and is worded so |
| MF2, "no package has a `license` field" | **Applied.** `cli/package.json:5` declares Apache-2.0; the claim now covers the three Python packages |
| MF3, Kilo "for now" | **Applied.** The phrase is not on Anaconda's page; replaced as proposed |
| SF1, OpenClaw "one person" | **Applied.** The Register's wording and the GitHub API date are cited; "solo" is Unverified throughout |
| SF2, Continue in §1.3 | **Applied.** Moved to §1.2 and cited to continue.dev; shutdown and read-only stay Unverified |
| SF3, thin R3.1 / R3.2 | **Applied.** New §3.1: a per-buyer table, the agent-builder row, the diligence additions and whether the verdict changes |
| SF4, Studio licence "not detected" | **Applied.** The repository tree holds only `docs/`, so no licence exists |
| SF5, 596 downloads over 30 days | **Applied.** First publish was 2026-11-13, so about 16 days; the stop check uses that baseline |
| SF6, Tiny agencies quote | **Applied.** The quote is not on the page and is replaced by its Metalab "Digital product studio" entry |
| NtH1, Bun headcount | **Applied** |
| NtH2, claude-mem | **Applied**, marked Unverified (secondary) |
| NtH3, Continue day | **Applied** ("sources disagree on the day") |

To stay near length, the NuxtLabs, Graphite, Indie Hackers and Heavybit items were cut. Each rested on search summaries only.
