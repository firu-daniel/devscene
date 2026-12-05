# AI demand research — synthesis

**Who reads this:** the maintainer deciding what, if anything, is worth building or selling with AI. **It owns:** the merged answer of eight forks over two rounds; where the forks disagree, or a revision moved a verdict, and how that is resolved; the cross-fork risks; one de-duplicated list of open questions. **It does not own:** the evidence. Every finding and number is cited to the fork section that holds it (`03 → §2`), and its sources are cited there. Nothing was re-researched; no web page was read for this file.

## How this was researched

**Date and route.** Both rounds ran on **2026-11-29**, on branch `chore_ai_demand_research`, cut from `dev` at `55bc8779`. A brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)) set the work. Round 1 ran forks 01–07 in parallel: 01–06 start from what start-ups and small teams build, and 07 from what buyers pay for, without reading 01–06. Round 2 ran fork 08 over the reviewed round 1 files. Every review, this synthesis's included, was **FAIL**; each file answers in its `## Review response`. **No file had a second review.**

| Fork | Round | Review (MF / SF / NtH) | Review checks | Final state (from its Review response) |
|---|---|---|---|---|
| [`01-revenue-leaders.md`](01-revenue-leaders.md) | 1 | [FAIL](reviews/01-revenue-leaders.md) (4 / 10 / 5) | 34 fetches, 3 searches; completeness leads from memory | All applied; Tome date dropped, not sourced |
| [`02-enterprise-demand.md`](02-enterprise-demand.md) | 1 | [FAIL](reviews/02-enterprise-demand.md) (2 / 7 / 6) | 23 fetches, 2 searches | All applied; NtH5 in part (Eurostat stays Unverified) |
| [`03-individual-demand.md`](03-individual-demand.md) | 1 | [FAIL](reviews/03-individual-demand.md) (2 / 14 / 5) | 31 fetches, 1 search | Applied; SF5, SF11, SF14, NtH5 in part |
| [`04-small-team-precedents.md`](04-small-team-precedents.md) | 1 | [FAIL](reviews/04-small-team-precedents.md) (2 / 11 / 8) | 33 fetches, 1 search | All applied; the AI vs non-AI reading reversed |
| [`05-services-and-implementation.md`](05-services-and-implementation.md) | 1 | [FAIL](reviews/05-services-and-implementation.md) (3 / 10 / 6) | 31 fetches, 2 searches | All applied; verdict moved (mid-market) |
| [`06-saturation-and-failure.md`](06-saturation-and-failure.md) | 1 | [FAIL](reviews/06-saturation-and-failure.md) (2 / 7 / 8) | 25 fetches, 1 search | Applied; SF1 by dropping the claim, SF6 and NtH8 in part |
| [`07-demand-side.md`](07-demand-side.md) | 1 | [FAIL](reviews/07-demand-side.md) (1 / 7 / 5) | 20 page fetches, 37 TED API queries, 0 searches | All applied; NtH3 in part; confidence in "people, not products" lowered |
| [`08-fit-and-odds.md`](08-fit-and-odds.md) | 2 | [FAIL](reviews/08-fit-and-odds.md) (3 / 8 / 4) | 14 fetches, 13 web claims, 0 searches | All applied; verdict moved (P3, P1, billing) |
| [`09-studio-donations.md`](09-studio-donations.md) | after the decision (2026-11-30) | [PASS](reviews/09-studio-donations.md) (0 / 9 / 5) | 25 fetches, 1 search, 13 repository citations | Applied; SF5 in part (no Thunderbird user count) |
| This synthesis | after 2 | [FAIL](reviews/README.md) (1 / 7 / 8) | 0 fetches, 0 searches; 47 fork citations, all §8.1 cells, the review table | See `## Review response` |

**Limits of the method, stated plainly.**
- The session's shared web-search budget **ran out during round 1**. Later research, every review and every revision used page fetches only; reviews ran 0–3 searches each.
- Every review fetched at least 14 pages and met the minimum of 12 checked claims, but **several searched less for gaps than the review brief asks**: fork 01's completeness leads came from the reviewer's memory, fork 03's reviewer could not source the gap it flagged, and 07 and 08 were reviewed with no search.
- Many primaries refused fetches (Gartner, Upwork, Fiverr, Clio, Business Wire); their figures are Unverified or secondary in the forks.
- No fork had a second review, so the revisions are unchecked.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a fork cites a source; its label carries over), **Inference** (this synthesis's own unless attributed), **Unverified** (as a fork marked it). `05 → §3.2` means fork 05, section 3.2. Forks 03, 04 and 08 have unnumbered sections and are cited by heading. **SIL** is `docs/scene-integration-layer-research/README.md`; **SIL-12** is its `12-revenue-odds.md`.

---

## 1. The answer in brief

**Enterprises** pay, measured in payments: 56.8% of US businesses on Ramp paid an AI vendor in October 2026 (`02 → §2`). Menlo estimates $176.8B of US enterprise deployment spend in 2026, 69% of it to the three labs; coding agents and workplace chatbots take 76% of application spend (`01 → §2`; `02 → §1`). Every other application category is $0.9B–$3.7B (`01 → §2`). Funded AI-natives lead legal and healthcare and are the named support and sales tools (`07` verdict; `01 → §2`), but whether incumbents lead support by spend is disputed (§9), and Ramp puts sales execution with incumbents (`02 → §3`). Incumbents keep systems of record.

**Individuals** pay too: an estimated $40B in 2026 (`03 → ## The market`). One assistant took about 70% of 2025 spend, and the median payer spends about $25 a month (`03` verdict). Specialist money sits in creative production, app-building, notetaking and habit apps, and about 6% of monthly AI payers remain after a year (`03 → ## Which categories earn`, `## Retention, churn and refunds`).

**What gets built where demand is shown:**

| Buyer | Where funded start-ups earn | Where teams of 1–20 have a sourced result |
|---|---|---|
| Enterprise | Coding, app builders, support agents, legal, medical, voice, search, AI video (`01 → §4`) | Self-serve tools for small businesses: support chat, social scheduling, SEO and lead tools, one MCP server (`04 → ## Business buyers`) |
| Individual | Creative video, music, image; app builders; slides; language learning (`03 → ## Which categories earn`) | Tools riding a new capability: AI photos, headshots, résumés, captions, a calorie app (`04 → ## Individual buyers`) |
| Either, as a service | Integrators and the labs' own ventures (`05 → §2`) | Network-sold consultants and productised agencies (`05 → §6`; `04 → ## Business buyers`, AEO Engine) |

**Inference:** the labs, incumbents and funded AI-natives collect most of the money. Small teams earn in niches too small for buyer surveys to rank; in the 8 of 18 precedents that state a channel, distribution came before or with the product (`04 → ## How the first customers came`). No fork finds a small seller with published revenue for what the maintainer has built: a coding-agent harness, a RAG library or a self-hosted video service (`04 → ## Patterns`, 7), though the categories around them are paid for (`01 → §2`; `07 → §3`).

---

## 2. Supply against demand

Does starting from demand (fork 07) give a different picture than starting from what start-ups build (01–06)? Fork 08 set them side by side (`08 → ## Supply against demand`). **They agree on where the money is, and differ on what a newcomer can take from it.**

### 2.1 Where they agree

- **Concentration.** Fork 07, unanchored, found what 01 and 02 found: coding and assistants take 76% of application spend, sold mostly by the labs (`07` verdict; `01 → §2`). All three rest on Menlo here (§10, risk 1).
- **The rest is small and held.** Other pools are $1–4B each, held by incumbents or funded AI-natives, and 96% of US AI users use a general assistant (`07 → §1`; `06 → §4`).
- **Sovereignty is stated far above what is paid.** Open-source models take 4% of enterprise model spend against 19% of tokens (`02 → §7`; `07 → §2`). The independent leg is BARC and Veeam (`06 → §7`).

### 2.2 Where they differ

| Kind of gap | Pockets | Evidence | Reading (`08 → ## Supply against demand`) |
|---|---|---|---|
| Demand with little supply | Support outcomes; archive metadata; SMB back office; AI Act help | Support spend +38% on budgets +2%, 4% expected ROI (Gartner via press, Unverified, `07 → §2`); the rest vendor surveys | The support gap is results, which is work; the rest is weak evidence |
| Supply with little paid demand | Coding-agent orchestration; consumer wrappers; EU sovereign stacks; generic automation gigs | Five orchestrators closed or retreated in a year, "a pattern in timing, not a shown cause"; Anthropic ships Code Review, PR Steward and Approvals (`08 → ## Supply against demand`, §2); Upwork automation counts falling (Unverified, `05 → §3.1`) | Builders stayed after the paid room closed or was taken |
| Demand met by people | Integration, training; AI video work; productised agencies | Malt agent demand 60x, measure unstated (`07 → §3`); Eurostat lack of expertise first (`07 → §1`) | Buyers want someone who makes AI work |

A gap runs the other way too. Small teams earn in **marketing, SEO and AEO tools, paid MCP servers and single-job consumer apps** (`04 → ## Patterns`, 2 and 6). Fork 07 does not list them (`07 → §4`). **Inference:** its sources (spend panels, buyer surveys, marketplaces, tenders) do not reach products this small. Fork 08 added them from fork 04 (P10, P18, P19).

### 2.3 What the difference means

**Inference.**
- **Demand-first points to services, at moderate confidence.** Its strongest small-scale signal is demand for a person: integration, agents, training, AI-regulation help (`07 → §3`). Fork 07 lowered this after review: among AI-titled TED procedures, 18 buy an application and 13 buy advice or training (`07 → §1`, verdict). It matches SIL's top answer, selling time (SIL → §1.2), and fork 07 is the one source of that answer here that is independent of SIL (§8.2).
- **Supply-first points to self-serve niche tools sold with distribution.** Consumer tools on a new capability, and tools for founders, marketers and SEOs; in the 8 of 18 that state a channel, distribution came before or with the product (`04 → ## Patterns`, 1, 3).
- **Both put the maintainer's built category in the wrong column.** Coding-agent orchestration is supply with little paid demand, and the platform ships parts of it. Archive video metadata, the direct fit for scenewise, has the weakest demand evidence (`08 → ### Reasoning for the cells that matter`).
- **Neither side is clean.** Demand-first measures growth from small bases; supply-first measures winners who chose to publish. They meet firmly only on concentration.

---

## 3. Enterprise demand

**Where the money goes** (Menlo 2026: nearly 400 US decision-makers plus a bottom-up model; Menlo invests in Anthropic):

| Category | US 2026 run rate | Growth | Who holds it |
|---|---|---|---|
| Coding | $34.0B | 7.7x | Claude Code and Codex $24.0B (70%); Cursor, Cognition, Factory, Lovable $10.1B |
| Enterprise chatbots | $25.0B | 3.0x | Labs' own apps $15.5B (62%) |
| Healthcare | $3.7B | 2.5x | OpenEvidence, Abridge; Epic ships its own charting (`01 → §6`) |
| Customer support | $2.7B | 4.3x | Sierra, Decagon; incumbent lead disputed (§9) |
| Legal | $1.8B | 2.8x | Harvey, Legora; Claude for Legal (`01 → §4`) |
| IT / Sales / Marketing / HR | $1.6B / $1.4B / $1.2B / $0.9B | 1.8–3.6x | ServiceNow 91%; Clay, Monaco; incumbents; Workday 68% |

Source: `01 → §2`; `02 → §1`; `07 → §1`. Ramp's panel confirms lab dominance by share of paying businesses (44.8% Anthropic, 40.6% OpenAI, October 2026), not the dollar sizes (`02 → §1`).

**Who earns the most.** Thirteen companies state $100M+ themselves, led by Cursor (>$1B, Nov 2025; bought by SpaceX, closed 2026-08-14), Lovable ($500M), ElevenLabs (>$500M) and Sierra ($400M+) (`01 → §3`). Fireworks and Modal passed $1B on their investor's word; Surge AI's $1B is anonymous press (`01 → §4`).

**Spend rises, returns do not.** Average spend ran 4.7x the prior year against a planned 1.9x (`02 → §1`), yet 37% of firms report any EBIT impact, flat (McKinsey, secondary). Packaged purchases reach production about half the time; integration is the first-ranked cause of pilot failure, security second (`02 → §5`). Returns are believed where results are verifiable; in support, 4% of leaders reached the expected ROI (Gartner release title, `02 → §6`).

**Buy, and a new substitute.** 76% of AI solutions were purchased in 2025, but nearly a third of McKinsey respondents built in-house with coding agents (secondary). **Inference:** a thin tool the buyer can rebuild in a week is exposed (`02 → §4`). No survey ranks the AI Act as a blocker, and Europeans who say vendor origin matters (77%, Deloitte) mostly buy US labs through EU regions (`02 → §7`; `07 → §2`).

**SMBs and the EU.** Wide and shallow: median US small-firm AI spend about $28 a month (JPMorganChase, `02 → §2`). 20.0% of EU firms with 10+ staff use AI; Romania is lowest listed at 5.2%. Among firms that considered AI, lack of expertise is the first reason for not adopting (`02 → §2`, `§7`; `07 → §1`).

---

## 4. Individual demand

**Size.** An estimated $12B (2025) and $40B (2026); the specialist pool was about $2–2.5B in 2025, half of it creative; Claude's net mobile revenue reached $104M in October 2026, so the labs' share is rising (`03 → ## The market`).

**Who pays.** About 3% of global users (Menlo estimate), 55% of US users self-reporting any paid product, 4.5% observed paying a lab plan; 13% of payers buy a second AI product. A mass market at $8–25 a month is held by the assistants; a power-user market at $100–900+ buys creative and agent tools, and the top 14% of payers bring 60% of spend. Agent users name Codex (35%) and Claude Code/Cowork (32%) (`03 → ## Who pays, and how much`).

**Price pressure.** ChatGPT Go at about $8 with ads, Copilot in Microsoft 365, Google One's AI tier. **Inference:** a $10–20 specialist app holds its price only with a finished artifact, a device, a habit loop or heavy compute (`03 → ## Price points that hold`).

**Retention.** AI apps convert trials better (8.5% against 5.6%) and earn more per payer in year one ($30.16 against $21.37), but keep 6.1% of monthly payers after a year against 9.5% (`03 → ## Retention, churn and refunds`). Across all apps, 17% of new apps reach $1k MRR in two years and 4.6% reach $10k (`03 → ## Concentration and the long tail`). Consumer failures take four shapes: a fad (Lensa), hardware a phone covers (Humane), a regulatory wall (Woebot, Character.AI), absorption (Jasper) (`03 → ## Failures and absorption`).

---

## 5. Small-team precedents

**Base rate.** On three hand-classified pages of TrustMRR, a listing fed by founders' payment providers (`04 → ## The base rate`):

| MRR | AI (n = 97) | Non-AI (n = 203) |
|---|---|---|
| $0 | 48% | 67% |
| $1–999 | 34% | 26% |
| $1,000–9,999 | 12% | 3% |
| $10,000+ | 5% | 3% |

**Inference** (`04`): about one AI listing in six earns $1,000 or more a month, the bucket €1,500 sits in. The sample is self-selected and alphabetical.

**Named results** (`04 → ## Individual buyers`, `## Business buyers`). Payment-synced: Postiz ($485k MRR, open source with a paid cloud, one person per a secondary source), Rezi, AEO Engine (an agency), SEOBot, Advanced GSC MCP ($4.9k MRR in about four months; key expired 18 Nov 2026, November incomplete). Through acquirers: Cal AI (>$30M a year, 7 staff) and Base44 ($80M from Wix). Self-reported: Photo AI, HeadshotPro, Submagic, Revid, Arcads.

**Patterns** (Inference, `04 → ## Patterns across the precedents`): two shapes, consumer tools on a new capability and self-serve B2B tools at $15–500 a month. In the 8 of 18 cases that state a channel, distribution came before or with the product, a pattern in stated cases, not a measured rate. Past about $1M ARR, "solo" usually means a founder plus 5–30 staff (Postiz excepted). Fast rises fall fast (SEOBot −66% from its window high), and visible wins are often exits (Base44, Cal AI).

**The maintainer's category.** Conductor (joined Meta), Terragon, Filomena and Plandex built in or next to DevScene's category and closed or retreated between November 2025 and November 2026, "a pattern in timing, not a shown cause" (`04 → ## Died, declined or absorbed`). Fork 08 adds Vibe Kanban for five (`08 → ## Supply against demand`, §2).

---

## 6. Services

**Enterprise implementation is large and being captured.** Accenture booked $5.9B of advanced-AI work in FY2025 (secondary, `05 → §1.1`). In 2026 OpenAI launched its Deployment Company with more than $4B; Anthropic announced Ode, aimed by its own announcement at "mid-sized companies"; Tomoro, Fractional AI and Faculty were bought. The lowest Claude services tier needs 10 certified individuals (`05 → §2`).

**Marketplaces grow AI work inside shrinking platforms.** Upwork's AI-skilled GSV rose 55% while total GSV fell 10.1% (8-K, `05 → §3.1`); Fiverr's active buyers fell 25.8% (secondary in `05 → §3.1`; Unverified in `07 → §3`).

| Channel | Price | Source |
|---|---|---|
| Upwork posted budgets, AI work | $15–40/h medians | `05 → §3.2` |
| Clutch, AI development firms | Typical project $10,000–49,999 | `05 → §3.2` |
| DACH consultants, AI or not | Median about €120/h net | `05 → §3.2` |
| Fractional chief AI officer | $7,800–13,000 a month (Unverified) | `05 → §3.2` |
| Productised receptionist agents | $49–800 a month as SaaS (Unverified, blog and vendor) | `05 → §4.3` |

**SMBs want training more than consultants.** 73% of Goldman Sachs' respondents want training and implementation help, with no spending figure (`05 → §4.1`), while about 10–12% per category skipped hiring outside help (PYMNTS, `05 → §4.2`). Indian IT clients ask for 25–30% less (`05 → §1.3`).

**Durable versus gold rush** (Inference, `05 → §5.3`). Durable: integration, evaluation and training tied to a buyer's own systems, sold through a network. Gold rush: generic agent and automation building on marketplaces. The loudest agency claims come from course sellers, and no agency failure rate exists (`05 → §5.1`, `§5.2`).

---

## 7. Failure and saturation

**How much.** In SimpleClosure's sample, AI's share of closures fell from 17.7% to 14.4%, which without a base rate shows neither over- nor under-representation; AI companies close younger and with cash left (`06 → §1`).

**Three routes recur** (Inference, `06 → §2`): unit economics that never covered compute (Character.AI, Figgs); the team absorbed and the product abandoned (Inflection, Windsurf, Humanloop, Relay, Aleph Alpha); and feature overlap with any platform that already has the users (Jasper, Huxe, meeting notes). Misreporting is a fourth, rarer route (Builder.ai, 11x; `01 → §1`). Held categories: consumer chat and images, coding agents, meeting notes, homework help (`06 → §4`), slides and writing (`01 → §6`).

**Price compression.** A fixed capability gets about 13x cheaper a year, while running frontier models got about 3–18x dearer (`06 → §6`). Wrappers lose their barrier; frontier users carry the vendor's price risk (Inference). AI gross margins averaged 45% in 2025 by survey (`01 → §5`).

**What held** (`06 → §7`):

| Defence | Verdict (Inference, fork 06) |
|---|---|
| B2B price above about $250 a month | Strongest measured: GRR 70%, NRR 85%, like B2B SaaS (small sample); under $50, GRR 23% |
| Workflow depth | Held, at the cost of sales and custom work |
| Distribution already owned | Held for incumbents; not a newcomer's defence |
| Proprietary model; data moat | Not a small-team option; argued, not measured |
| Regulated vertical; on-prem / sovereignty | Mixed; the leading German sovereign vendor was absorbed |

Labs also kill their own products (Sora app, Atlas, Agent Builder), so a lab entering is not proof it holds a category (`06 → §3`).

---

## 8. Fit and odds for the maintainer

### 8.1 Fork 08's odds

**Every cell is Inference**: P(threshold within horizon | the pocket attempted alone from December 2026), under **S1** (60 hours a month, about 35 of them reach); under S0 (25 hours), about a third. **(a)** is one paid invoice; **(c)** about €1,500 a month over the horizon's last three months (Assumption). Cells do not add across pockets (`08 → ## How this was researched`).

| # | Pocket | (a) 12 m | (a) 24 m | (c) 12 m | (c) 24 m | Code* |
|---|---|---|---|---|---|---|
| P3 | AI integration for SMB and mid-market | 25–45 | 40–60 | 6–14 | 14–26 | A |
| P11 | Fractional AI lead | 6–14 | 10–22 | 4–10 | 7–16 | A, as proof of practice |
| P4 | Training and enablement | 12–25 | 20–40 | 2–6 | 5–12 | A, as material |
| P5 | Support knowledge and escalation work | 8–18 | 15–30 | 1–5 | 4–10 | A |
| P18 | Paid MCP tools agents call | 12–25 | 20–35 | 1–4 | 3–8 | A |
| P19 | Single-job consumer apps | 12–25 | 20–35 | 1–4 | 3–8 | I |
| P6 | Creator video tools, self-serve | 10–20 | 15–30 | 1–4 | 3–8 | A in part |
| P10 | Marketing, SEO, AEO tools | 8–18 | 12–25 | 1–4 | 2–7 | I |
| P9 | Sales research, CRM | 6–15 | 10–22 | 1–3 | 2–6 | I |
| P7 | Archive and broadcast video metadata | 3–10 | 8–18 | ≤2 | 2–6 | A (scenewise) |
| P16 | SMB phone agents | 4–12 | 6–16 | 1–3 | 2–6 | I; D if built |
| P1 | Coding-agent tooling | 1–4 | 3–7 | ≤1 | ≤3 | A technically; D if built before buyers |

\* The maintainer's code: **A** advantage, **I** irrelevant, **D** distraction. Source: `08 → ### The odds`, `## Per demand pocket`. Rows are reordered roughly by (c) at 24 months. Seven pockets sit at 8% or less for (a) at 24 months and 4% or less for (c): AI Act services (P14, 5–12 / 1–4 is the highest), sovereign line (P15), legal and clinical (P13), public tenders (P17), SMB back office (P12), systems of record (P8) and general assistants (P2). Fork 08 holds the ordering, "people-work ahead of products, harness products last", with moderate confidence, and every number with low confidence (`08` verdict).

### 8.2 Against the Scene suite odds (SIL → §1.1)

| This research | SIL route (S1, 24 m) | Relation |
|---|---|---|
| P3 integration | R1 services (40–60 / 14–26) | **Equal**: a wider pool against oversupply, Ode and no authorship moat (`08 → ### Reasoning`) |
| P4 training | R3 training (20–40 / 5–12) | **Equal**, same offer and reach |
| P11 fractional lead | R2 retainers (18–35 at (a)) | **Below** at (a): needs a track record |
| P1 coding-agent tooling | R4 team tier (6–15), R9 dashboard (7–15) | **At or below their low ends**, 3–7: Claude Ship partly covers audit and approvals |
| P18, P7 | Nearest is R5 paid connectors (adopter-gated, 3–9 at (a) 24 m); P7 has none | **New**: product paths that need no suite adopter; both thin |

**The agreement is partly built in.** Fork 08 set P3 and P4 equal to R1 and R3 by construction (`08 → ### The odds`), and fork 05, the supply-side services fork, takes several anchors from SIL's fork 08 (Liu's proposals, NobleProg, ClaudeLog, the DACH and French rates; `05 → §3.2`, `§6`). Only fork 07 reaches "sell time" without SIL, and it holds that at moderate confidence (`07` verdict). P3 and R1 are one route with two offers, not two chances. SIL's best combined odds stay C3, services plus training (45–65 / 16–30 at 24 months), and C5, adding sponsorship (55–75 / 17–32) (SIL → §1.1); no P cell exceeds them, and P cells do not add. This research lowers the harness-product routes and adds two adopter-free tests and one one-client income.

### 8.3 An ordered first step and a stop rule

Proposals (Inference), only as far as the forks support them.

| Order | Step | Stop rule |
|---|---|---|
| 0 | Record hours (S0 or S1) and the income target (`08` OQ6; SIL → §9) | — |
| 1 | P3: a fixed-price "RAG or agent over your documents in 4 weeks, €4–8k" (Assumption) to 30 named EU firms of 20–200 staff; P4: one priced half-day workshop to the same list | No signed proposal by month 6; SIL-12's workshop stop |
| 1, same conversations | Ask whether self-hosting changes their price (P15). Asking this list fork 08's P1 question ("what does Claude Ship not cover?"), which it aims at Claude Code teams, is this synthesis's recombination | — |
| 2, if hours allow | P18: one narrow paid MCP server at $15–30 a month; or P7: a fixed-price pilot tagging 100 archive hours, offered to 10 archives or MAM resellers | Under 10 subscribers, or no acceptance, at month 4 |
| After P3 work exists | P11: a 6-month, 2-days-a-month advisory at a fixed fee | — |

Source: `08 → ### The odds`. SIL's month 3 check (about 20 qualified conversations under S1) and month 6 check (a signed proposal) apply unchanged (SIL → §9). Every stop ends at "nothing here is worth selling", which the framing accepts.

### 8.4 The maintainer's decision after this research (2026-11-30)

**A decision, recorded here; not a research finding.** Every Scene suite component stays open source and free, the team features and `devscene-flow-host` included. Monetising the suite is not the focus. The only payments are donations through DevScene Studio and GitHub's Sponsor button.

What this closes (Inference, from the route names):
- **Here:** P1, coding-agent tooling sold as a product.
- **In SIL:** every route that sells a suite product: R4 team tier, R5 paid connectors, R7 licence-required payment, R8 private delivery, R9 hosted dashboard, R10 other hosted, and the combinations built on them (C2, C4, and the "tier on request" part of C5).

What stays: R11 sponsorship, now with Studio donations as a second channel. That channel is new; neither research sized it, so SIL's R11 cells (45–65% for a first sponsor, 1–3% for about €1,500 a month at 24 months under S1) are its only anchor (SIL → §1.1).

**Revisable (2026-12-03).** This decision holds until evidence proves a revenue path; then whatever here blocks that path is dropped. Its one reason for closing the governance key was the current licence: anyone can clone the repository, strip the key and resell. The licence is not a constraint on revenue, so if a governance or enterprise variant can hold against that, the closure is reverted ([`../scene-integration-layer-research/README.md`](../scene-integration-layer-research/README.md) → `## Maintainer rulings (2026-12-03)`, R4.1 and R4.2).

The decision covers the suite, not the maintainer's time. Selling integration work, training or a fractional role (P3, P4, P11) sells no suite product, so it is untouched; whether to pursue it stays open.

**How Studio asks** is fork 09's ([`09-studio-donations.md`](09-studio-donations.md)), written after this synthesis. It recommends: a permanent Sponsor link on the Dashboard; a thumbs up/down "How did this run go?" on a Done run's Details screen, where thumbs up shows one support line (from the third Done run, at most 3 times a year, "Don't ask again") and thumbs down opens a pre-filled issue; ratings kept local; GitHub Sponsors only, with no donor perks. It rejects a satisfaction ladder ending in Donate as judgement, not evidence, and leaves the odds at SIL's R11 cells.

---

## 9. Where forks disagree, and moved verdicts

| Point | Forks | Resolution |
|---|---|---|
| Is Menlo's customer support incumbent-led? | 01 keeps support and customer success apart (`01 → §2`); 02 reads them as one $2.7B category incumbents lead (`02 → §6`); 07 agrees with 02 (`07 → §1`) | **Unresolved**: same PDF, two readings. Treat as open |
| Character.AI's Chapter 11 date | 03: 2026-11-09 (Sacra, Unverified); 06: 2026-10-12 (TechCrunch) | Use 06's date |
| AI vs non-AI on TrustMRR | 04's draft said AI earned no more; its review showed the opposite | Revised: 18% vs 6% at $1k+, small sample (`04 → ## The base rate`) |
| Small figure gaps | Eurostat 70.3% vs 70.89%; Ramp Oct vs Aug 2026; Tome 10M vs 25M users; Gamma's ~50 staff (03, Business Wire, unchecked: 403 for both reviewers) | No reading changes; Gamma's headcount unchecked |
| SMB spend | Thryv: 53% spend $100+ a month (vendor survey, `07 → §1`); JPMorganChase median about $28 (bank data, `02 → §2`) | Prefer the bank data |
| n8n demand | Malt n8n 14x (`07 → §3`); Upwork n8n jobs falling (Unverified, `05 → §3.1`) | Both can hold; supply caught up (`08`) |
| Headless billing | 04: one post on a separate pool (Unverified); 08: Anthropic's pages | Contradicted for own use (§10) |

**Moved verdicts** (each fork's `## Review response`). 05 no longer calls mid-market integration the most durable pocket, because Ode targets it. 07 withdrew "about half of AI tenders are consultancy" and lowered its confidence in "people, not products". 08 lowered P3 to R1's cells and P1 to 3–7. 06 dropped its "no over-representation" reading.

---

## 10. Cross-fork risks

1. **Menlo's Anthropic investment sits behind the largest figures.** Coding at $34.0B with Claude Code and Codex at 70%, the labs at 69% and the $40B consumer figure are Menlo's; Menlo invests in Anthropic and several winners it names (`02 → §1`). Ramp confirms the direction, not the sizes. Forks 01, 02 and 07 lean on the same PDF, so their agreement is not three checks.
2. **Headless billing and third-party terms.** Fork 04's report that `claude -p` and the SDK moved to a separate pool is contradicted by Anthropic's pricing page ("one pool") and changelog 2.1.323; the one separate meter is for Anthropic's own PR agents, so DevScene on an adopter's login stays on the subscription (Inference). The binding risk is the Agent SDK rule that third parties may not "offer claude.ai login or rate limits" without approval; it needs Anthropic's written answer before any paid line (`08 → ## The 15 June 2026 billing claim`).
3. **Platform absorption.** Claude Ship covers PR review, fixing and merge policy for Team and Enterprise on GitHub, with PR Steward and Approvals in public beta and the pages undated, so their timing against SIL-12 is Unverified (`08 → ### Reasoning`); the labs sell implementation directly (`05 → §2`); Anthropic cut Windsurf's model access at under five days' notice (`06 → §2`).
4. **Survivorship, inflated ARR, US-only data.** Revenue figures are winners' choices to publish; tiny-team failures go unrecorded (`06`); the one filed figure, Fin's $283M, sits well below its >$400M claim (`01 → §1`); no EU or Romanian consumer survey exists (`03`).
5. **Research method.** No web search after round 1, many primaries refused, one review per file, much of forks 04 and 05 self-reported.
6. **Distribution is the gate.** In the 8 of 18 precedents that state a channel, distribution came before or with the product (`04 → ## How the first customers came`); the maintainer's traction is 2 stars and 596 npm downloads in 16 days, CI restores included, unpromoted (`08 → ## How this was researched`).
7. **Margin exposure.** Frontier-dependent products carry the vendor's price risk (`06 → §6`).

---

## 11. Open questions

De-duplicated. Items 1–9 need real buyers or a fact about the maintainer; item 10 is desk work.

1. **Does a named EU firm sign a €4–8k fixed-price integration offer from a sole trader**, and at what real rate (`08` OQ1; `05` OQ1, OQ4; `07` OQ1)?
2. **What are the maintainer's hours, network and target amount?** Every (c) cell moves with them (`08` OQ6; `04` OQ5).
3. **Is a DevScene run on an adopter's Pro or Max login within Anthropic's third-party terms?** Ask in writing (`08` OQ5; `04` OQ2).
4. **What do Claude Code teams still lack after Claude Ship, and do they budget for tooling around it** (`08` OQ4; `02` OQ2)?
5. **Do archives or broadcasters have a reachable budget line; would creators pay for video analysis** (`08` OQ2; `02` OQ4; `03` OQ1; `07` OQ5)?
6. **Do paid cohorts hold past M3–M6, and will a buyer pay above about $250 a month for a workflow no platform already ships** (`08` OQ3; `06` OQ1–OQ3; `04` OQ3)?
7. **Is EU sovereignty a purchase or a checkbox** (`07` OQ3; `02` OQ3; `06` OQ4)? **Which customer-service failures can a small supplier fix** (`07` OQ2)?
8. **What does a first security questionnaire cost a sole vendor, and can one reach a lab partner channel** before Ode reaches the mid-market (`02` OQ5; `05` OQ3, OQ5)?
9. **Do EU individuals pay at US rates after VAT and store fees** (`03` OQ3)?
10. **Desk gaps:** a full TrustMRR count (`04` OQ1); a neutral n8n series (`05` OQ2); TED awards by supplier size (`07` OQ4); cohorts below the leaders (`01` OQ2); enterprise AI retention (`02` OQ1).

---

## 12. Verdict

The demand is real and measured in payments, and the labs, incumbents and funded AI-natives collect most of it: coding agents and assistants take about three-quarters of US enterprise application spend, one assistant took about 70% of 2025 consumer spend, and every other pool is $1–4B and held (`01`, `02`, `03`, `07` verdicts). Demand-first and supply-first agree on that. Demand then points to people; supply to self-serve niche tools sold with distribution in place. About one in six verified AI listings earns $1,000 or more a month (`04` verdict), and several visible wins ended as exits. No fork finds a small seller earning from what the maintainer has built. Five coding-agent orchestrators closed or retreated in a year (a pattern in timing, not a shown cause), and Anthropic ships parts of that category. The one pocket where scenewise fits directly has the weakest demand evidence. For one EU developer, selling integration work ranks first, at SIL-12's R1 odds: 40–60% for a first paying customer and 14–26% for about €1,500 a month within 24 months, at 60 hours a month with promotion. Training follows at R3's odds (`08` verdict). This partly restates SIL by construction; fork 07 is the one independent leg. Every probability is low-confidence Inference. The research ran without web search after round 1 and with one review per file. On 2026-11-30 the maintainer kept the whole suite free and open source, with donations and sponsorship as its only payments (§8.4). That removes P1 and SIL's product routes; selling time still ranks first, and the non-suite products (P18, P7) are unaffected. "The demand is served by others, and only selling time fits a small team, on modest odds" is a fair reading. The framing accepts it.

## Review response

- **MF1** Applied. §1 cites `07` and `01 → §2`, marks support incumbency disputed and notes Ramp's sales-execution finding.
- **SF1** Applied. §2.3's first bullet carries fork 07's moderate confidence and the TED split (18 applications, 13 advice or training).
- **SF2** Applied. The reason fork 07 omits small products is now labelled Inference and reworded to its sources' reach.
- **SF3** Applied. §12 gives integration at R1's odds and training at R3's; §8.2 names SIL's C3 and C5 as the best combined odds, which no P cell exceeds.
- **SF4** Applied. §8.2 says the agreement is partly built in (P3/P4 equal R1/R3 by construction; fork 05 shares SIL-08's anchors) and that fork 07 is the only independent leg; §2.3 and §12 point to it.
- **SF5** Applied. Restored CI restores, the GSC MCP key expiry, Unverified receptionist prices, Claude Ship's beta and undated pages, "a pattern in timing", and (c)'s Assumption label.
- **SF6** Applied. §1, §2.3, §5, §10 and §11 now use fork 04's "before or with the product", for the 8 of 18 that state a channel.
- **SF7** Applied. §1 and §12 say no fork finds a small seller with published revenue, and note that the surrounding categories are paid for.
- **NtH1** Applied. Agent-user shares cite `03 → ## Who pays, and how much`.
- **NtH2** Applied. Upwork figures labelled as its 8-K; only Fiverr is secondary.
- **NtH3** Applied. Gamma's headcount is "unchecked (Business Wire 403)".
- **NtH4** Applied. The 70% consumer share is dated 2025.
- **NtH5** Applied. §8.3 says asking the P3 list the Claude Ship question is this synthesis's recombination of fork 08's P1 test.
- **NtH6** Applied. P18's row names R5 (3–9 at (a), 24 months) as the nearest SIL route.
- **NtH7** Applied. §3–§11 cut, seven low pockets in §8.1 folded into one sentence; about 5,000 words without table pipes.
- **NtH8** Applied. Cursor's SpaceX acquisition (closed 2026-08-14) is noted in §3.
- **Verdict:** the conclusion did not move. It now states integration and training at their separate odds, and says the agreement with SIL is partly built in.
