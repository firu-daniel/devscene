# AI demand research — Fit and odds

**Who reads this:** the maintainer deciding what, if anything, to build or sell, and the synthesis author. **It owns:** where buyer-side demand (fork 07) and builder-side supply (forks 01–06) disagree; for each demand pocket, what entry costs a one-person EU developer, whether a small team has a sourced precedent there, whether the maintainer's code helps, and a judgemental range for a first paying customer and for about €1,500 a month at 12 and 24 months, with the cheapest test against real buyers; a check of fork 04's report on Anthropic's headless billing. **It does not own:** new market evidence (forks 01–07 hold it), the suite's own routes and their odds (`docs/scene-integration-layer-research/12-revenue-odds.md`, cited as **SIL-12**; its synthesis `README.md` as **SIL**), prices, legal readings, or a decision.

## How this was researched

- **Date and route.** 2026-11-29, round 2. I read forks 01–07 with their `## Review response` and reviews, SIL, SIL-12 and this repository's `README.md`. Citations read `07 → §4`. Fork 04 has no numbered sections, so it is cited by heading.
- **Web.** WebSearch was unavailable. WebFetch and curl filled one gap, the billing question (§4), from eleven Anthropic pages, all retrieved 2026-11-29:
  - `code.claude.com/docs/en/` pages: `headless`, `costs`, `agent-sdk/overview`, `approvals-setup`, `approvals`, `claude-ship`, `pr-steward`, `code-review`;
  - `llms.txt`;
  - two support articles;
  - `claude.com/pricing`;
  - the Claude Code changelog on GitHub.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
  - **Documented:** a fork or a page states it.
  - **Inference:** my own conclusion.
  - **Unverified:** as a fork marked it, or a self-reported figure.

  **Every probability is Inference.** Carried facts keep their fork's label.
- **Carried caveats** from fork review responses:
  - Eurostat's 70% figure is Unverified (`02` NtH5).
  - Malt's base years and measure are unknown (`07` NtH3; `05 → §3.1`).
  - The Fractional AI deal date rests on the review (`05` MF3).
  - Sources that returned 403 (Upwork, Fiverr, Gartner, Clio) are Unverified.
- **Frame** (kept to SIL-12's):
  - **Conditioning.** P(threshold within horizon | the pocket is attempted alone from December 2026) under **S1**: 60 h a month, about 35 h of it reach (SIL-12 → `### One effort budget`). Under S0 (25 h), read about a third of each cell.
  - **(a)** One paid invoice.
  - **(c)** About €1,500 a month over the horizon's last three months (Assumption).
  - **Not additive.** Cells do not add across pockets.
- **Anchors.**
  - **Self-serve.**
    - On fork 04's TrustMRR slices, 50 of 97 listed AI products (52%) earn above $0 MRR and 17 (18%) earn $1,000 or more. This is Inference on a hand classification, biased upward (`04 → ## The base rate`).
    - RevenueCat: 17% of apps reach $1k MRR in two years (`03 → ## Concentration and the long tail`).
    - €1,500 is about $1,750.
  - **Services.** SIL-12 R1 under S1: 25–45 / 40–60 at (a), 6–14 / 14–26 at (c), for 12 / 24 months. R2 and R3 also come from SIL-12 → §2.
- **Assets** (`README.md`; SIL → §2–§4):
  - DevScene, a headless, unattended Claude Code harness;
  - GraphScene, whose standalone audience is "probably small to none";
  - retrieval backends, which answer a `search_docs` MCP tool;
  - TraceScene and Studio;
  - scenewise, a self-hosted video-understanding service, not in this repository, whose first consumer is the maintainer's own app.

  Traction: 2 stars and 596 npm downloads in 16 days, CI restores included, with no promotion (SIL-12).

## Supply against demand

Fork 07 ranked 16 pockets from the buyer side without reading forks 01–06 (`07 → §4`). Set against what forks 01–06 found built and earning, they differ in three ways. Readings are Inference on the cited facts.

### 1. Demand with little supply, or little small-team supply

| Pocket (07 #) | Buyer-side evidence | Supply in 01–06 | Reading |
|---|---|---|---|
| Support outcomes (#5) | Spend +38% on budgets +2%; 4% reached expected ROI (Gartner via press, Unverified, `07 → §2`) | Funded leaders: Sierra $400M+ (`01 → §4`). Chatbase: $10M ARR, bootstrapped, 26 staff (`04 → ## Business buyers`) | The gap is in results, not products. What buyers lack (knowledge clean-up, escalation design) is work (`07` OQ2) |
| Media archive and video metadata (#16) | Vendor surveys only (`07 → §4`) | **None found**. No self-hosted video-understanding product has published revenue (`04 → ## Patterns`, 7), and no source sizes the market (`02` OQ) | Unsupplied, and the weakest demand evidence |
| SMB back office (#11) | 25% of owners want to hand off bookkeeping (vendor survey, `07 → §1`) | No small team; accounting suites hold it | Stated, weakly paid |
| Household AI; small professional firms (`07 → §5`) | Investor observation; firms use general tools (Unverified) | Nothing in 03 or 04 | Unshipped, and unproven as demand |
| AI Act compliance (#12) | Malt AI-regulation demand +380% (`07 → §3`) | Comp AI (SOC 2) left the small-team path with $34M raised (`04`) | Buyers want a person; law firms and the Big Four supply one |

### 2. Supply with little paid demand

- **Coding-agent orchestration.** Coding is the largest pocket ($34.0B), and Claude Code and Codex take 70% of it (`07 → §4`, #1).
  - **Small products closed.** Five in or next to DevScene's category closed or retreated between November 2025 and November 2026:
    - Conductor, Terragon, Filomena and Plandex (`04 → ## Died, declined or absorbed`);
    - Vibe Kanban, shut for lack of a business model (SIL → §4.1).

    Fork 04 calls this "a pattern in timing, not a shown cause". Conductor joined Meta.
  - **Anthropic documents three agents as Claude Ship** (Documented, `code.claude.com/docs/en/claude-ship.md`). The pages are undated, so whether they came before or after SIL-12 is Unverified.
    - **Code Review** reviews pull requests and is generally available.
    - **PR Steward** "pushes commits to address review feedback, and attempts to fix failing checks and resolve merge conflicts" (`pr-steward.md`).
    - **Claude Approvals** is a policy check that "can block a merge" (`approvals-setup.md`).
- **Consumer wrappers in categories the labs took** (`03 → ## Failures and absorption among consumer products`; `06 → §3–§4`). 96% of US AI users use a general assistant (`07 → §1`), and ChatGPT took about 70% of 2025 consumer spend (`03` verdict).
- **EU sovereign stacks.** Stated demand sits far above paid demand.
  - Aleph Alpha was absorbed (`06 → §2`).
  - Open source takes 4% of spend against 19% of tokens (Menlo, used by `02` and `07`).
  - BARC and Veeam are the independent check: stated, but not acted on first (`06 → §7`).
- **Generic automation and agent gigs.** Malt shows n8n up 14x (`07 → §3`). The one time series found has Upwork n8n, Zapier and Make job counts falling since mid-2025 (Unverified, `05 → §3.1`), at posted medians of $15–35 an hour (`05 → §3.2`). **Inference:** growth from small bases and falling counts can both hold, and supply appears to have caught up.

### 3. Demand met by people, not products

- **Implementation, integration and training** (#6).
  - **Demand.** Eurostat ranks lack of expertise first (Unverified in `02`), and Thryv finds 70% of SMBs need more training (`07 → §3`).
  - **Who takes the money.** Integrators and the labs' ventures book it, Ode with Anthropic included, which is aimed at "mid-sized companies" (`05 → §1.1`, `§2`).
  - **What small teams get.** Gigs at $15–35 an hour, or network-sold projects at $10k–50k (`05 → §6`).
- **AI video for marketing** (#8). Freelancers do this work (Unverified, `07 → §3`).
- **Productised agencies.** AEO Engine earns $192k MRR from 62 clients (payment-synced, `04`).

**Agreement.** Paid money is concentrated, and the labs take most of it directly (01, 02 and 07 verdicts). The other pools are $1–4B each, held by incumbents or funded AI-natives (`07 → §1`; `06 → §4`). The one measured defence is price. AI products above about $250 a month retain like B2B SaaS (GRR 70%), and those under $50 lose most revenue within a year (`06 → §5`). That AI sample is small, and its bucket sizes are not stated.

## Per demand pocket: entry, precedent, fit

**Code:** **A** = advantage, **I** = irrelevant, **D** = distraction (building takes hours from selling). **Precedent** means a sourced 1–20-person team earning in the pocket. Entry costs are Inference unless cited.

| # | Pocket (source) | Capital · sales · compliance · team | First revenue | Small-team precedent | Code |
|---|---|---|---|---|---|
| P1 | Coding-agent tooling: harness, team tier, dashboard (07 #1) | Low · developer self-serve, team outreach · Anthropic terms, DPA if hosted · 1 | 6–12 months, adopter-gated (SIL-12 → R4, R9) | None earning; five closures | **A** technically; **D** if built before buyers |
| P2 | General assistants (07 #2, #3) | Compute · mass market · GDPR, minors · large | — | None; labs hold it (`06 → §4`) | **I** |
| P3 | AI integration for SMB and mid-market: RAG, agents, Claude Code rollout (07 #6) | Low · network, proposals · contracts, DPA, insurance (no EU price sourced, SIL-12 OQ4) · 1 | 1–3 months from first conversation | Network-sold consultants; a self-reported n8n consultant (`05 → §5.1`, `§6`) | **A**: DevScene for rollout; retrieval for RAG, 30% of Malt AI projects (`07 → §3`) |
| P4 | Training and enablement (07 #6) | Low · outreach, content · little · 1 | 2–4 months | Priced offers, earnings unpublished: NobleProg (a training firm, not small); Builder Methods $299 a seat, no seat count (SIL → §4.1); ClaudeLog publishes no prices | **A** as material |
| P5 | Support knowledge and escalation work (07 #5) | Low · support leads · GDPR · 1–3 | 2–4 months | Chatbase grew from a solo founder to 26 staff. SiteGPT, solo, lost about half its MRR (Unverified, `04`) | **A** (retrieval, evaluation) |
| P6 | Creator video tools, self-serve (07 #8) | GPU, ads · affiliates, virality · AI-content marking from 2 Dec 2026 (`02 → §7`) · 1–14 | Weeks, given distribution | Submagic: captions, 13–14 staff (Unverified); Revid (Unverified) | **A** in part: scenewise does captions and chapters, but demand is mostly generation (`07 → §3`) |
| P7 | Archive and broadcast video metadata (07 #16) | GPU · enterprise, MAM integration · security review, DPA (`02 → §7`) · 1–5 | 6–18 months | **None found** | **A** directly (scenewise) |
| P8 | IT, HR and data in systems of record (07 #9) | Medium · enterprise · the incumbent's platform · 5+ | — | None. Incumbents hold 91% of IT and 68% of HR (`07 → §4`) | **I** |
| P9 | Sales research and CRM (07 #10) | Low · outbound · GDPR on prospect data · 1–7 | 1–3 months | GojiberryAI: 7 staff, $424k MRR payment-synced, then YC (`04`) | **I** |
| P10 | Marketing, SEO and AEO tools (`04 → ## Patterns`, 2) | Low · founder and SEO audiences · little · 1+ | Weeks to months | 6 of fork 04's 11 B2B rows. SEOBot fell 66% from its peak, and AEO Engine is an agency (`04`). Incumbents lead the $1.2B marketing pool (`07 → §1`) | **I** |
| P11 | Fractional AI lead (`05 → §6`) | None · network, track record · contract · 1 | 2–6 months | Platform benchmarks only, $7.8k–13k a month (Unverified); no named income | **A** as proof of practice (public DevScene runs) |
| P12 | SMB back office (07 #11) | Medium · crowded · financial data · 3+ | — | None | **I** |
| P13 | Legal and clinical tools (07 #4, #7) | Medium to high · regulated, long · heavy · 3+ | 12+ months | None small; leaders funded (`01 → §4`) | **I** |
| P14 | AI Act services (07 #12) | Low · network · needs a lawyer (Inference) · 1 + lawyer | 3–6 months | None | **I** (TraceScene audit trails at most) |
| P15 | Sovereign / self-hosted as its own line (07 #14) | Medium · enterprise · hosting duties · 3+ | 12+ months | None; Aleph Alpha was absorbed | **A** only as a selling point. It "does not create" a deal (`02 → §9`) |
| P16 | SMB phone agents (07 #15) | Low · local SMBs · consent, recording · 1–3 | 1–3 months | Self-reported only; SaaS at $49–800 a month (`05 → §4.3`) | **I**; **D** if built |
| P17 | Public tenders (07 #13) | Low · bureaucracy, references · procurement rules · usually a partner | 6–12 months | None | **I**. Romanian AI notices are mostly equipment (`07 → §1`) |
| P18 | Paid MCP tools agents call (`04 → ## Patterns`, 6) | Low · self-serve · little · 1 | 1–4 months | Advanced GSC MCP: about $4.9k MRR in about 4 months (payment-synced). Its key expired 18 Nov 2026, so November is incomplete | **A**: `search_docs` is already an MCP tool; scenewise could be one |
| P19 | Single-job consumer apps (`03`, `04`) | Ads · distribution · app stores, VAT · 1–7 | Weeks | Cal AI (7 staff), absorbed | **I** |

### The odds

All cells are Inference, in percent, under S1. "≤n" means indistinguishable from noise below n.

| # | (a) 12 m | (a) 24 m | (c) 12 m | (c) 24 m | Anchor and adjustment | Cheapest test with real buyers |
|---|---|---|---|---|---|---|
| P1 | 1–4 | 3–7 | ≤1 | ≤3 | SIL-12 R4 (6–15) and R9 (7–15), cut to their low ends (below) | SIL-12's prepay mock and LOI tests, opening with "what does Claude Ship not cover for you?" |
| P2 | ≤1 | ≤1 | ≤1 | ≤1 | Labs | None |
| P3 | 25–45 | 40–60 | 6–14 | 14–26 | **Equal to SIL-12 R1**; ups and downs offset (below) | A fixed-price "RAG or agent over your documents in 4 weeks, €4–8k" (Assumption), offered to 30 named EU firms of 20–200 staff. Stop at month 6 with no signed proposal |
| P4 | 12–25 | 20–40 | 2–6 | 5–12 | **Equal to SIL-12 R3**: same offer, same reach | R3's priced half-day workshop, offered to the P3 list |
| P5 | 8–18 | 15–30 | 1–5 | 4–10 | P3 with a narrower buyer, about half | A paid two-week help-centre audit, pitched to 20 SMBs that pay for Intercom or Zendesk AI |
| P6 | 10–20 | 15–30 | 1–4 | 3–8 | Self-serve anchor, lowered for GPU cost and generation-led demand | A priced "chapters and captions" page shown to one creator community (`03` OQ1). Stop if under 2% start checkout |
| P7 | 3–10 | 8–18 | ≤2 | 2–6 | R1's (a), cut by about two thirds for no precedent and an enterprise cycle | A fixed-price paid pilot tagging 100 archive hours, offered to 10 broadcasters, archives or MAM resellers. Stop at month 4 with no acceptance |
| P8 | ≤1 | 1–3 | ≤1 | ≤1 | Incumbent-held | None |
| P9 | 6–15 | 10–22 | 1–3 | 2–6 | Self-serve anchor, halved for crowding and an outbound-led channel | None recommended; no code edge |
| P10 | 8–18 | 12–25 | 1–4 | 2–7 | Self-serve anchor; (c) lower, as the precedents fell or are services | None recommended |
| P11 | 6–14 | 10–22 | 4–10 | 7–16 | Below SIL-12 R2 (18–35 at 24 m), as it needs a track record; (c) near (a), since one client clears it | Offer P3 and P4 contacts a 6-month, 2-days-a-month advisory at a fixed fee |
| P12 | ≤2 | 1–4 | ≤1 | ≤1 | Incumbent-held | None |
| P13 | 1–4 | 2–6 | ≤1 | ≤2 | Regulated, no fit | Only with a domain partner |
| P14 | 3–8 | 5–12 | ≤2 | 1–4 | P3, discounted for the missing legal skill | Only paired with a lawyer, as a technical inventory |
| P15 | 1–4 | 2–8 | ≤1 | ≤2 | Aleph Alpha; stated far above paid | Ask every P3 and P7 prospect whether self-hosting changes their price |
| P16 | 4–12 | 6–16 | 1–3 | 2–6 | Easy local sale; SaaS sets the price | Not recommended |
| P17 | 1–3 | 2–6 | ≤1 | 1–3 | No precedent; tender barriers | Bid once as a subcontractor on an AI-titled TED tender |
| P18 | 12–25 | 20–35 | 1–4 | 3–8 | Self-serve anchor; (c) low at under $50 | One narrow paid MCP server at $15–30 a month. Stop at month 4 under 10 subscribers |
| P19 | 12–25 | 20–35 | 1–4 | 3–8 | Self-serve anchor, unchanged | Only to learn distribution |

### Reasoning for the cells that matter

- **The self-serve anchor (P6, P9, P10, P18, P19).** This is Inference.
  - **(a).** Fork 04's 52% of listed AI products above $0 is the ceiling. It is discounted twice:
    - for self-selection into the listing (×0.5–0.7);
    - for starting with no audience (×0.6–0.9), because all 8 fork 04 precedents that state a channel had distribution first (`04 → ## How the first customers came`).

    That gives about 15–35% by month 24. Month 12 is taken as about 60% of month 24 (Assumption).
  - **(c).** The 18% at $1k or more (TrustMRR) and RevenueCat's 17% both sit below €1,500, and sub-$50 products retain worst (`06 → §5`). Hence 3–8%.
  - **Per pocket.** P18 and P19 keep the anchor. P6 is lowered for GPU cost and generation-led demand, and P9 and P10 for crowding.
- **P3 equals R1.** The first draft gave P3 C3's cells without arguing for them. Weighing the factors:
  - **Up:** a wider pool. Any firm can buy, and no suite adopter is needed (`07 → §3`).
  - **Down:**
    - "a RAG or agent" sits in the segment where supply has caught up, at $15–35 an hour (§2 above; `05 → §3.2`);
    - P3 gives up R1's authorship moat;
    - about 10–12% of AI-using SMBs per category skip outside help (`05 → §4.2`);
    - the mid-market is Ode's stated target (`05 → §2`);
    - Romania's 5.2% adoption adds little locally (`05 → §4.1`).

  With no basis for a net step, R1's range stands. P3 and R1 are one route with two offers (as in SIL-12's C3), not two chances.
- **P11.** At the platform benchmark (Unverified), one engagement clears (c). It needs a track record that P3 would build first (Inference).
- **scenewise's two pockets.**
  - **P6** has self-reported precedents (Submagic), but demand is mostly for generation, and distribution decides.
  - **P7** fits scenewise exactly, but has no precedent, only vendor surveys, an enterprise cycle and named incumbents (Veritone, Moments Lab; `07 → §4`).

  *Inference:* the pocket where the code is a real advantage is the one where demand is least proven.
- **P1 sits at SIL-12's low ends.** Claude Ship partly covers SIL's paid candidates #1 (audit) and #2 (approvals) (SIL → §3). It partly realises SIL-12 OQ5's risk: "approvals, audit or wider analytics in Claude Team would cut R4 and R9".
  - **Stated limits** (Documented, `claude-ship.md`, and `approvals.md` / `pr-steward.md` → Availability):
    - Team and Enterprise plans only;
    - PR Steward and Approvals are in public beta;
    - none of the agents works with Zero Data Retention, the HIPAA configuration or customer-managed encryption keys;
    - Approvals runs on github.com only, including GitHub Enterprise Cloud. PR Steward runs on github.com or GitHub Enterprise Server.
  - **What that leaves a self-run layer** (Inference): Pro and Max individuals, non-GitHub hosts, and ZDR or regulated organisations. Individuals pay little, and regulated organisations need compliance that a sole trader cannot easily provide. The gap is real but thin.

## The 15 June 2026 billing claim

**The claim.** Filomena's author writes: "On June 15 2026 the subscription stopped subsidizing agents. The `claude -p` command, the Agent SDK, and third-party apps built on it moved to a separate metered credit pool", while "Interactive Claude Code stayed on the subscription". This rests on a single post (Unverified, `04 → ## Died, declined or absorbed`).

**What Anthropic's pages say** (Documented; fetched 2026-11-29):

| Page | Bearing |
|---|---|
| `claude.com/pricing` | Claude Code "shares the same usage limits as the rest of your plan, so your work in the terminal and your chats draw from one pool" |
| Changelog, 2.1.323 | "Improved the Fable limit message in `-p`, SDK, IDE and cloud sessions": `-p` and SDK sessions meet plan limits |
| `docs/en/headless` | "bare mode doesn't use your subscription login". The page singles out bare mode, which implies a plain `claude -p` does use the subscription login |
| `docs/en/costs`; support 12429409, 11145838 | Subscribers "have usage included in their subscription"; usage credits apply past the limit. No headless pool, no June 2026 date |
| `docs/en/claude-ship` | Anthropic's own PR agents bill usage credits "separately from your plan's included usage". This is the one documented separate meter |
| `docs/en/agent-sdk/overview` | "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK" |

**Finding** (Inference on Documented text).
- **For a user's own use, the pages contradict the claim.**
  - The pricing page says the terminal and chats "draw from one pool".
  - The changelog puts `-p` and SDK sessions under plan limits.
  - Nothing fetched moves them to a separate pool, though the pages may have changed since June.
- **What the post may be describing.** It may mean Claude Ship's separate meter, or the third-party login rule.

**Bearing on routes that run Claude Code headless** (Inference):
- **DevScene on an adopter's own login stays on the subscription.** SIL-12's adopter-gated odds need no extra cut, though heavy runs drain plan usage, then credits.
- **The SDK login rule binds products that run Claude Code for customers.** That covers R10 and hosted P1 products, whose customers bring API keys (SIL → §4.4). It does not cover R9, a push-only dashboard.
- **Open question.** Whether the DevScene CLI on an adopter's Pro or Max login counts as "offering claude.ai login" needs Anthropic's written answer before any paid line (SIL → §4.3).

## Against the scene-integration odds

SIL-12's top answer, selling time (SIL-12 → §5.1), is reached here again from the buyer side (`07 → §3`; `05` verdict), so P3 and P4 carry R1's and R3's cells.

This research adds three things:
- **P11**, a one-client income that can follow P3.
- **Two product paths that need no adopter**, both thin: P18 and P7.
- **P1 at the low ends of R4 and R9.**

Reach remains the bottleneck, so SIL-12's month 3 and month 6 checks apply unchanged.

## Open questions

1. Does a named EU firm sign a €4–8k fixed-price integration offer from a sole trader? Only the P3 test settles this. It also sets the maintainer's real rate against the $15–35 medians.
2. Do archives or broadcasters have a budget line a small vendor can reach, or do they buy only through their MAM vendor (`02` OQ; `07` OQ5)?
3. Do agent owners keep paying for narrow MCP tools past M3–M6 (`06` OQ)?
4. What do Claude Code teams still lack after Claude Ship? Ask first where it is unavailable: Pro and Max users, GitLab or Bitbucket teams, and ZDR or HIPAA organisations.
5. Is a DevScene run on an adopter's own Pro or Max login within Anthropic's terms for a third-party tool? Ask Anthropic in writing.
6. What are the maintainer's network and target amount? The (c) cells move with both (SIL-12 OQ2–OQ3).

## Fork verdict

Supply and demand agree that paid AI money is concentrated in coding agents and assistants the labs sell directly, and that the remaining $1–4B pools go to incumbents or funded AI-natives. They differ in three places: demand with no supply found (archive metadata, SMB back office, support outcomes, all on weak evidence); supply with little paid demand (coding-agent orchestration, where five small products closed and Anthropic ships Claude Ship, EU sovereign stacks, generic automation gigs); and demand met by people (integration, training, AI video work). For one EU developer at 60 hours a month with promotion, selling integration work is still the best route, at SIL-12's R1 odds: 40–60% for a first paying customer and 14–26% for about €1,500 a month within 24 months. Training follows at R3's odds, and a fractional AI lead role is the one-client income that can follow a track record. Self-serve products (paid MCP tools, creator video, consumer apps) give a first sale at about 15–35% against fork 04's 52%-above-$0 base rate, but an income at only 3–8%. scenewise in archive metadata is the one pocket where the code is a clear advantage and the least proven (8–18% for a payer, 2–6% for an income), and coding-agent tooling sits at SIL-12's low ends, 3–7%. Anthropic's pricing page and changelog contradict fork 04's claim that headless `claude -p` moved to a separate pool; the documented separate meter covers Anthropic's own PR agents, and the binding rule is that third-party products may not offer claude.ai login. Every number is low-confidence Inference; I hold the ordering (people-work ahead of products, harness products last) with moderate confidence.

## Review response

- **MF1** Applied. The text now reads "96% of US AI users use a general assistant (`07 → §1`)" and adds fork 03's ~70% spend share.
- **MF2** Applied. The count is five: fork 04's four plus Vibe Kanban (SIL → §4.1).
- **MF3** Applied. Code Review, PR Steward and Approvals are described separately from `claude-ship.md`, `pr-steward.md` and `approvals-setup.md`. Only Approvals is described as able to "block a merge".
- **SF1** Applied. P3 is set equal to R1, with each factor named and the absence of a net step argued. The C3 origin of the first draft is acknowledged. P4 is stated as equal to R3.
- **SF2** Applied. Every self-serve (a) range is anchored on fork 04's 52% above $0, with the discounts stated. P18 and P19 are now equal, and P6 sits lower, with reasons.
- **SF3** Applied. P1 now sits at the low ends of R4 and R9 (3–7). Claude Ship's timing is Unverified because the pages are undated. Its plan, beta, ZDR/HIPAA/CMEK and host limits are carried into P1 and OQ4, fetched by curl.
- **SF4** Applied. New rows: P8 (07 #9), P9 (07 #10), P10 marketing/SEO/AEO tools, and P11 fractional AI lead, each with odds.
- **SF5** Applied. The column now reads "priced offers, earnings unpublished". NobleProg is noted as not small, ClaudeLog as unpriced, and Builder Methods as SIL → §4.1 with no seat count.
- **SF6** Applied. Scoped to "the 8 cases that state a channel".
- **SF7** Applied. The SDK rule is limited to R10 and hosted P1 products, and R9 is excluded with the reason.
- **SF8** Applied. Prose and tables are trimmed from 4,828 to about 4,270 words before this section, tables and URLs included, so slightly over the target, and the verdict is 7 sentences.
- **NtH1** Applied. "Independently" is dropped, and BARC/Veeam (`06 → §7`) is named as the independent leg.
- **NtH2** Applied. Now "lack of expertise" (Eurostat, Unverified in fork 02) and "70% need more training" (Thryv).
- **NtH3** Applied. CI restores, the GSC MCP key expiry, ChartMogul's small sample, and the "pattern in timing" caveat with Conductor's Meta move are all carried.
- **NtH4** Applied. Added the pricing page's "one pool" wording, changelog 2.1.323 and the `claude-ship.md` separate meter, and corrected the page count. The finding moves from "not confirmed" to "contradicted for a user's own use".
- **Verdict moved.**
  - P3 fell from 45–65 / 16–30 to R1's 40–60 / 14–26.
  - P1 fell to 3–7.
  - Fractional AI lead was added.
  - The billing finding is firmer.
  - The ordering is unchanged.
