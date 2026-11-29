# Scene integration layer research — rough odds of revenue, per route

**Who reads this:** the maintainer choosing which route to try first, how hard, and when to stop (R3.6, R3.8), and the writer of the rewritten synthesis. **It owns:** a judgemental probability range for each route in forks 05–11, alone and in the combinations worth having, at four revenue thresholds, two horizons and two effort scenarios; the anchors, survivorship adjustment and reach requirement behind each range; the cheapest test with real companies for each, with its stop rule. **It does not own:** new evidence (forks 01–11 gathered it), prices for the suite, legal readings (forks 04, 11), or a decision.

## How this was researched

- **Date and route.** 2026-11-29, round 3, last fork. Sources: `_brief.md` (R3.1–R3.8), issue #497, forks 01–11 each with its `## Review response`, and every file in `reviews/`, cited as **F05 §3** and so on. No web page and no repository file beyond the forks was read.
- **What the estimates stand on.** The forks hold reviewer-checked data: prices and tiers of comparable products (F06 §2, F07 §3.1, F10 §5), precedents with published numbers (Sidekiq, Healthchecks.io, Plausible, GitHub Sponsors totals, Babel, PySimpleGUI, Valsorda, Speedshop: F03 §3–§4, F07 §3.3, F08 §1), acquisitions (F09 §1), licence and legal texts (F04, F11), in-house builds and competitors (F10 §3, §5). Each estimate is anchored on those. What no source gives is the step from "comparable tools earn this way" to "DevScene would": the share of users or teams who pay (F03 §4.3), the share of a solo maintainer's income from services (F08 §1.3), and willingness to pay in this niche (F10 §9). Each route names that **gap**.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`. **Every probability is Inference**: a judgement anchored on sourced numbers, not a measurement. Carried facts keep their fork's label.
- **No new factual number.** Every price, count and rate is a fork's; arithmetic on them is shown and is Inference. Assumptions this fork makes (thresholds, hours, a pilot price, conversion rates in reach sums) are labelled **Assumption**. Dollars, euros and pounds are treated as roughly equal for order-of-magnitude counts.
- **R3.7.** Today's 2 stars, 2 forks and 596 npm downloads in the first 16 days, CI restores included (F09 §3), measure the absence of promotion. They set the starting audience, not a ceiling.

### The frame every estimate uses

| Element | Definition |
|---|---|
| **Conditioning** | Each cell is P(threshold reached within the horizon \| the route is attempted from December 2026 at the stated budget). R4 and R9 also assume the product is built (R3.1 for R4; F07 §8's build for R9, which eats the first months of route time). Routes this fork recommends not attempting (R6, R8, R10) are marked **if pursued anyway**; R12 is conditioned on no effort, as a by-product |
| **Horizons** | 12 and 24 months |
| **(a) Any paying customer** | At least one paid invoice of any size |
| **(b) Covers direct costs** | Route revenue at least equal to its out-of-pocket spend (entity, contracts, lawyer, insurance, servers, merchant fees), time excluded. No fork sources an EU figure for these (F07 §4.3, F08 OQ7), so no amount is set |
| **(c) Part-time income** | **Assumption:** average route revenue of about €1,500 a month over the horizon's last three months |
| **(d) Full income** | **Assumption:** about €4,000 a month over the same three months |

**Why those two amounts.** They are this fork's assumed thresholds, not the maintainer's targets, and the maintainer should replace them with their own. Sourced anchors make them plausible: €103 an hour × 15 billed hours ≈ €1,545, and × 39 hours ≈ €4,017 (F08 §3.2; a self-selected survey of German-speaking freelancers, mostly software and IT, with no AI rate). Speedshop's $3,000 retainer is about twice (c) and three-quarters of (d) (F08 §3.1). The odds scale with the amounts: a higher target lowers every (c) and (d) cell.

### One effort budget

| Scenario | Total per month | Split |
|---|---|---|
| **S0, no promotion** | **25 hours** | All route work: offer page, pricing, calls, contact with the maintainer's existing network and inbound leads. No articles, posts, talks or cold outreach. This is fork 08 §5.3's 20–25 h budget with its outreach and writing removed |
| **S1, sustained promotion** | **60 hours** | 25 h route work plus 35 h promotion: an article every two weeks, cross-posted to dev.to, LinkedIn and an own blog; a monthly public run report from real runs; one Show HN at a release; community answers; a talk proposal a quarter; cold outreach to about 10 Claude Code teams a month |

Paid delivery hours sit outside both totals. A combination splits the same total; it never adds a budget per part (§4).

**Fork 08's stops, rescaled for S1.** Fork 08 set month 3, 9 and 12–15 stops for 20–25 h that already included outreach and writing (F08 §5.3). S1 spends about 2.4 times as much (60 / 25), most of it on reach, so the reach target rises and the proposal stop comes earlier (Inference):
- **Month 3:** about 20 qualified conversations with teams running Claude Code (F08: about ten). Fewer: change the channel once.
- **Month 6:** no signed proposal: stop or re-scope the paid route (F08: month 9).
- **Month 12:** no second paying client, or no repeat retainer: stop (F08: month 12–15).

**S1's own stop.** By month 6, S1 must show at least one of: one outside adopter, judged by issues, forks with commits or contact (F10 §9, stop 3), or the month 3 conversation count reached. If neither, drop to S0's 25 h; promotion has not produced reach. No fork sources a reader-count benchmark, so the maintainer may add one.

---

## 1. The routes

| # | Route | Source |
|---|---|---|
| R1 | Services: fixed-price readiness, setup and pilot | F08 §3.3; F05 row C |
| R2 | Retainers, offered as the first product | F08 §3.1, §3.3 |
| R3 | Training: team workshops, courses, a paid community | F08 §5.2; F10 §5.4 |
| R4 | Governance team tier, self-run, EE licence; any self-run agent-builder features fold in here, since F06 §5.3 finds they add no new line but might raise its price | F05 §3.1; F06 §6.2–§6.3 |
| R5 | Paid connectors (Jira, Linear, Slack) sold alone | F05 §3.3; F06 §2.6 |
| R6 | GraphScene scale features, the Sidekiq pattern | F06 §2.1, L3 |
| R7 | Licence-required payment for future versions | F05 §3.10; F11 §3 |
| R8 | Private delivery, source open to payers | F05 §3.4; F04 §3 |
| R9 | Hosted run-analytics dashboard, push-only | F07 §8 |
| R10 | Other hosted shapes: runs, traces, retrieval, builder, remote Studio | F07 §2, §7 |
| R11 | Sponsorship and donations | F05 §3.11; F03 §3 |
| R12 | Acquisition or paid acqui-hire | F09 |
| R13 | No monetisation | F05 §3.9 |

**Folded.** The closed bridge survives under R3.1 only as R4's delivery vehicle (F06 §6.2). Paid script drivers and team-only wiring (F05 options 5, 6) charge future versions, as R7 does; read them at R7's numbers or below. A paid Postgres store is ruled out (F05 §3.8).

---

## 2. The estimates

All cells Inference, in percent. "≤2" means 2 or below, not distinguishable from noise. The cells already carry the survivorship adjustment in §3.

| Route | Thr. | S0, 12 m | S0, 24 m | S1, 12 m | S1, 24 m |
|---|---|---|---|---|---|
| **R1 Services** | a | 6–15 | 10–22 | 25–45 | 40–60 |
| | b | 5–12 | 8–18 | 20–40 | 35–55 |
| | c | 1–5 | 2–7 | 6–14 | 14–26 |
| | d | ≤2 | 1–3 | 2–6 | 5–12 |
| **R2 Retainers** | a | 2–7 | 4–10 | 10–20 | 18–35 |
| | b | 2–6 | 4–9 | 10–19 | 17–33 |
| | c | 1–3 | 1–5 | 4–10 | 8–18 |
| | d | ≤1 | ≤2 | 1–4 | 3–8 |
| **R3 Training** | a | 2–5 | 3–7 | 12–25 | 20–40 |
| | b | 1–4 | 2–6 | 10–22 | 16–34 |
| | c | ≤1 | ≤2 | 2–6 | 5–12 |
| | d | ≤1 | ≤1 | ≤2 | 1–5 |
| **R4 Team tier** | a | 1–3 | 1–5 | 3–8 | 6–15 |
| | b | ≤1 | ≤3 | 1–4 | 4–10 |
| | c | ≤1 | ≤1 | ≤2 | 2–5 |
| | d | ≤1 | ≤1 | ≤1 | ≤2 |
| **R5 Connectors** | a | ≤1 | ≤2 | 1–4 | 3–9 |
| | b | ≤1 | ≤1 | ≤3 | 2–6 |
| | c | ≤1 | ≤1 | ≤1 | ≤2 |
| | d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R6 Scale** (if pursued anyway) | a | ≤1 | ≤1 | ≤1 | 1–3 |
| | b | ≤1 | ≤1 | ≤1 | ≤2 |
| | c, d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R7 Licence-required** | a | 1–3 | 1–4 | 1–5 | 3–8 |
| | b | ≤2 | ≤3 | ≤3 | 2–5 |
| | c | ≤1 | ≤1 | ≤1 | ≤2 |
| | d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R8 Private delivery** (if pursued anyway) | a | ≤1 | 1–2 | 1–3 | 2–7 |
| | b | ≤1 | ≤1 | ≤2 | 1–5 |
| | c | ≤1 | ≤1 | ≤1 | ≤2 |
| | d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R9 Hosted dashboard** | a | 1–3 | 1–5 | 3–8 | 7–15 |
| | b | ≤2 | 1–3 | 2–5 | 4–10 |
| | c | ≤1 | ≤1 | ≤1 | 1–3 |
| | d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R10 Other hosted** (if pursued anyway) | a | ≤1 | 1–3 | 1–4 | 3–10 |
| | b | ≤1 | ≤1 | ≤2 | 1–5 |
| | c | ≤1 | ≤1 | ≤1 | 1–3 |
| | d | ≤1 | ≤1 | ≤1 | ≤1 |
| **R11 Sponsorship** | a = b | 5–15 | 10–25 | 30–50 | 45–65 |
| | c | ≤1 | ≤1 | ≤2 | 1–3 |
| | d | ≤0.5 | ≤0.5 | ≤1 | ≤1 |
| **R12 Acquisition** (by-product) | any sale | ≤0.5 | ≤1 | ≤1 | 1–3 |
| **R13 No monetisation** | a | unsolicited sponsors only: R11 under S0 | | | |

---

## 3. Per route

**Survivorship adjustment, applied to every revenue route.** The paying precedents (Valsorda, Speedshop, Sidekiq, Porzio, Healthchecks.io, Plausible) are survivors, and no services failure was documented (F08 §1.3). The forks do hold failures: Vibe Kanban, used daily by thousands, shut for want of a business model (F10 §5.3); two orchestration products over Claude Code shut in 2026 (F10 §9); Toodles' paid licence found "zero paid users" (F08 §1.3); core-js's funding requests were ignored at 250 million downloads a month (F08 §1.3); no solo maintainer was found selling a harness licence or team key (F10 verdict). Against a first draft anchored on the survivors, the S1, 24-month cells were cut by about 5 points at (a) and by about a fifth to a quarter at (c) and (d) for R1–R3, and by about a third at every threshold for R4, R7 and R9, where those failures bear most directly. The adjustment is itself a judgement.

### R1. Services: setup and pilots

- **Anchors.** One solo case on his own tool: Valsorda, six five-figure retainers after about four months of recruiting, with a strong network (F08 §1.1, §2). Generic Claude Code rollout is already sold (NobleProg, ClaudeLog; F08 §3.1, §4.4). Enterprise is over half of Claude Code's revenue (F10 §2). No outside adopter and no measured time saved (F08 §4.1–§4.2).
- **Reasoning.** No build, so the clock starts on day one; a fork cannot sell it under the name (F05 row C). Under S0 only the maintainer's existing network can buy, which no fork measures. S1's outreach creates the reach every earner had first.
- **Arithmetic. Assumption:** a fixed-price pilot at €5,000–10,000, between NobleProg's £4,800 course and Liu's $20,000 illustrative build proposal (F08 §3.1); at €103 an hour that is about 49–97 hours of delivery. (c) needs about €4,500 a quarter: one low-priced pilot each quarter. (d) needs about €12,000 a quarter: one or two pilots every quarter, or a pilot plus a retainer.
- **Why (d) sits at about two-fifths of (c).** (c) needs one sale a quarter; (d) needs a pipeline that repeats every quarter. Few solo pipelines are that steady within two years.
- **Gap.** Whether teams on Claude Code buy setup of this harness from its author at that price, and what share of conversations convert.
- **Moves it.** Up: a public reference adopter; Claude Partner Network directory reach for a sole trader (F08 OQ4). Down: vendors closing the gap a buyer pays to fill (F10 §5.1); a costly CRA reading (F08 §4.3).
- **Test and stop.** Fork 08 §5.3's offer page, team list and one free pilot for a case study, with the rescaled stops above.

### R2. Retainers

- **Anchors.** Speedshop: $3,000 a month, six-month term, 41 businesses since 2024, behind a book and workshop audience; it sells Rails performance expertise around a tool, not setup of Puma (F08 §1.1). Valsorda's own-tool retainers are five figures a year (F08 §3.1), so as little as about $830 a month each.
- **Reasoning.** A retainer is bought by someone who already depends on the tool, so few buy one cold.
- **Why (c) is about half of (a).** One Speedshop-priced retainer clears (c), but an own-tool retainer may be priced nearer Valsorda's low end, so (c) may need two. A six-month term may also have ended before the last quarter.
- **Gap.** The share of setup clients who renew into paid ongoing access.
- **Test and stop.** Offer a retainer at the end of every pilot. Stop offering it as a separate product if the first three pilot clients decline.

### R3. Training

- **Anchors.** NobleProg, from £4,800 for 21 hours (F08 §3.1); Builder Methods Pro, $299 a seat a year, beside a free MIT method at 5,644 stars (F10 §5.4); Husain and Shankar's $4,500 cohort, revenue unpublished, and Liu's courses, now closed (F08 §5.2).
- **Reach needed.** (c) needs about €18,000 a year: about 60 seats at $299, or four group workshops a year at NobleProg's price. **Assumption:** if 1–3% of regular readers buy a seat, 60 seats need about 2,000–6,000 regular readers. Workshops instead need about four bookings a year from about 120 outreach contacts. Two years of S1 plausibly yields the workshop path; the reader path needs an audience near Agent OS's.
- **Gap.** Whether teams pay for this process rather than generic Claude Code courses; Builder Methods publishes no seat count (F10 OQ5).
- **Test and stop.** One priced half-day team workshop, offered to the outreach list and in two articles. Stop after three months with no booking. Run a cohort only on presale, refunded below a minimum the maintainer sets.

### R4. Governance team tier, self-run

- **Anchors.** Audit, approvals, budgets and fine-grained permissions are gated almost everywhere, but those vendors are hosted or large, so the gating "shows what customers accept paying for, not that a solo maintainer's module would sell" (F06 §4). OpenHands Teams charges $500 a month for 10 users, on 94,533 stars and about $24M raised (F10 §5.1, §7). Claude Team already gives spend controls (F06 §4) and member analytics (F06 §2.4). Counter-base-rate: Vibe Kanban, Toodles, and no solo team-key seller (above).
- **Paying share.** F03 §4.3's "small fraction of 1%" is F03's Inference from an Unverified per-user figure (PySimpleGUI's "600 of hundreds of thousands"). A per-team share is likely higher, since one company pays for many users, but no fork sources one.
- **Reach needed.** At $500 a month, (c) needs about 3 paying teams, (d) about 8. At a per-user-like 0.1–0.5%, 3 payers need 600–3,000 adopting teams; at an **assumed** per-team 1–5%, 60–300 teams with several members running DevScene. Today there are none outside. S1 would have to produce on the order of a hundred multi-member adopters within about 18 months; the cells judge that unlikely.
- **Gap.** The paying share of multi-member adopting teams, and how much room Claude Team leaves.
- **Test and stop.** Before building: ask every multi-member adopter and R1 client to prepay or sign a letter of intent for audit and approvals, the most consistently gated (F06 §6.4). Build only on one commitment. Stop if none of the first five multi-member teams commits within three months (F10 §9, stop 2).

### R5. Paid connectors, alone

- **Reasoning.** Grafana sells third-party connectors (F03 §1.2), but no fork checked which systems adopters run (F03 OQ3). Alone, a connector needs an adopter with that system who pays separately; inside R4 it is one more reason to buy.
- **Gap.** Which trackers and chat tools adopters run.
- **Test and stop.** Ask each adopter and prospect. Drop the route if no two prospects name the same tracker by month 9.

### R6. Scale features (if pursued anyway)

Sidekiq sold scale to an existing user base (F03 §4.1); GraphScene's standalone audience is "probably small to none" (F01 verdict). **Gap:** any outside GraphScene user. **Test:** none; reopen if one appears (F06 OQ5).

### R7. Licence-required payment

- **Anchors.** PySimpleGUI failed: "hundreds of users and only a handful of paid licenses" (F03 §4.2). Three .NET relicensings are installed in volume, revenue unpublished (F03 §2.2). No solo team-key seller was found (F10). Every Apache copy stays free, and protection over largely agent-written code is unsettled (F11 §2.2).
- **Reasoning.** It needs a relicense that costs adoption while adoption is the bottleneck. Promotion helps less here than elsewhere, because it widens a funnel that the licence then narrows: S0 is about half of S1, not a third.
- **Gap.** Whether companies pay when a licence asks, rather than stay on the Apache version.
- **Test and stop.** Do not relicense to test. In R1 and R4 conversations, ask whether a company would buy a commercial licence for future versions. Relicense nothing unless one says yes in writing. For `graphscene/` and `devscene-flow-host/`, decide before the npm release that first ships them (F11 OQ4).

### R8. Private delivery (if pursued anyway)

R4 delivered privately: it guards against leakage at a cost to evaluation and trust (F04 §3.3), and no leakage is measured. **Test:** none; move to it only on measured leakage (F05 §3.4).

### R9. Hosted run-analytics dashboard

- **Anchors.** Fork 07's one surviving hosted shape: push-only, no credential, code or prompt (F07 §7–§8). Its "about $100 a month" is "for comparison only … not a forecast" (F07 §8). Build about 10–15 days plus 3–5 legal days, then 2–4 h a week (F07 §8): about four to six months of the 25 h route budget, so it goes live around month 5–6. Healthchecks.io earns about $21.5 per customer a month ($14,043 / 652) after nine years (F07 §3.3). Counter-base-rate: Vibe Kanban.
- **Reach needed.** At about $100 a month, (c) needs about 15 paying teams and (d) about 40. Its data comes from DevScene runs, so payers come from adopters. **Assumption:** if 5–10% of multi-repository adopting teams pay, (c) needs about 150–300 of them.
- **Gap.** Whether teams pay for cross-repository run analytics, hosted or self-run (F07 OQ6), beside what Claude Team bundles.
- **Test and stop.** A mock built from this repository's 96 run records (F06 §2.4), shown to outreach teams with a prepay link. Build only if three teams commit within two months. Then F07's rule: stop after six months live with no payer, or past about 30 working days spent.

### R10. Other hosted shapes (if pursued anyway)

Hosted agents have willing payers (F07 §3.1, §7). The rejection rests on operator risk: one breach reaches every customer, the processor bears the burden of proof, and Anthropic's terms leave no margin on usage (F07 §4–§5). Terragon shut (F10 §5.3). **Gap:** not demand but whether one person can carry the risk, which a test with companies does not close. **Test:** none.

### R11. Sponsorship and donations

- **Anchors.** A cumulative mean of about $1,430 per Sponsors recipient since 2019, skewed (F03 §3.1); PySimpleGUI about $150 a month at peak, with tens of thousands of corporate users (F03 §3.1); core-js's ignored requests (F08 §1.3); the large earners sold a product or retainers through the button (F03 §3.2). Any sponsor counts for (a); direct costs are near zero, so (b) equals (a).
- **Reach needed.** (c) is about €18,000 a year, 12.6 times a recipient's whole cumulative mean, and ten times PySimpleGUI's peak. **Assumption:** at €5 a month per sponsor, that is 300 steady sponsors; organisations gave nearly 40% in 2022 (F03 §3.1), so a few company sponsors would cut that. No promotion plan in the forks reaches it in two years.
- **Gap.** The median yield for a tool of this size; GitHub publishes no distribution (F03 §3.1).
- **Test and stop.** Sponsor tiers and a link in the README and Studio; no stop, but do not count it as income. Keep donations below cost until a lawyer reads the CRA (F05 §3.9).

### R12. Acquisition

Every precedent had millions of users, a credentialed team, customers or a buyer already depending on it; DevScene has none (F09 §3). The one solo case followed hundreds of thousands of stars (F09 §1.2; "solo" Unverified). Zero profit sells for zero (F09 §1.4). **Gap:** sub-$10M prices, almost never disclosed (F09 OQ1). **Test:** none; stay acquirable at no cost (F09 §5).

### R13. No monetisation

It earns nothing beyond unsolicited sponsors, and it is where every stop rule lands. These odds do not settle fork 05's "cannot decide" (F05 §3.9): they put most income thresholds low, not at zero.

---

## 4. Combinations worth having

S1 only, at its fixed 60 h total: 35 h promotion plus the 25 h route work split as shown. Under S0, a combination is roughly its best member plus a few points.

| Combination and route-hour split | Thr. | S1, 12 m | S1, 24 m | Why (Inference) |
|---|---|---|---|---|
| **C1. Services + sponsorship** (22 h services, 3 h sponsorship) | a | 35–55 | 50–70 | Sponsors add small, early payers |
| | b | 25–45 | 40–58 | |
| | c | 6–14 | 14–27 | Sponsorship adds at most a point or two at (c) |
| | d | 2–6 | 5–12 | |
| **C2. Services, then team tier on request** (25 h services; the tier build takes route hours only after a client commits) | a | 25–45 | 40–60 | Year one is R1 |
| | b | 20–40 | 35–55 | |
| | c | 6–14 | 15–28 | Warm buyers and references (F08 §5.2) |
| | d | 2–6 | 6–13 | |
| **C3. Services + training** (13 h services, 12 h training; articles shared with promotion) | a | 30–50 | 45–65 | Each part gets half the selling time, but workshops reuse content and escape the hours cap (F08 §5.2) |
| | b | 25–45 | 40–60 | |
| | c | 7–16 | 16–30 | |
| | d | 2–7 | 6–14 | |
| **C4. Dashboard + team tier** (25 h build and sell) | a | 3–9 | 8–18 | Same adopters, two prices; builds use most of year one |
| | b | 2–5 | 5–12 | |
| | c | ≤2 | 2–6 | |
| | d | ≤1 | ≤2 | |
| **C5. Services + training + sponsorship, tier on request** (12 h, 10 h, 3 h) | a | 40–60 | 55–75 | The cheapest portfolio; each part tests demand for the next |
| | b | 30–50 | 45–65 | |
| | c | 8–17 | 17–32 | Thinner selling per part limits the lift over R1 |
| | d | 2–7 | 6–14 | |

**C2's tier alone.** The tier's own odds of any paying customer, threshold (a), by month 24 are 5–12%, against 6–15% for R4 alone: fewer months on sale, but to warmer buyers, and it is never built for nobody. That favours C2 on hours spent, not on odds.

**The complement.** Under C5 and S1, the odds that nothing is earned within 24 months are about 25–45%. Under S0, running R1 and R11, they are about 60–80%; the two are correlated through reach, so this is not a simple product.

---

## 5. Ranking, confidence and bias

### 5.1 Ranking

Criterion: S1 at 24 months, by (c), then by (a).

| Rank | Route | (a) | (c) | (d) |
|---|---|---|---|---|
| 1 | R1 services | 40–60 | 14–26 | 5–12 |
| 2 | R2 retainers | 18–35 | 8–18 | 3–8 |
| 3 | R3 training | 20–40 | 5–12 | 1–5 |
| 4 | R4 team tier | 6–15 | 2–5 | ≤2 |
| 5 | R11 sponsorship | 45–65 | 1–3 | ≤1 |
| 6 | R9 hosted dashboard | 7–15 | 1–3 | ≤1 |
| 7 | R10 other hosted, if pursued anyway | 3–10 | 1–3 | ≤1 |
| 8 | R5 connectors | 3–9 | ≤2 | ≤1 |
| 9 | R7 licence-required | 3–8 | ≤2 | ≤1 |
| 10 | R8 private delivery, if pursued anyway | 2–7 | ≤2 | ≤1 |
| 11 | R6 scale; R12 acquisition | 1–3 | ≤1 | ≤1 |

Combinations by the same criterion: C5 (17–32), C3 (16–30), C2 (15–28), C1 (14–27), C4 (2–6).

**In short.** Selling the maintainer's time is the only route with about even odds of a customer and a real, minority chance of part-time income within two years, and only with sustained promotion. Everything that needs DevScene adopters first sits near 5–15% for any payer and a few percent for an income, because it needs on the order of a hundred outside teams and there are none yet. Sponsorship nearly always yields something and almost never an income.

### 5.2 Confidence

- **Every S1 cell: low.** Prices and rates are well sourced; conversion and what promotion yields are not. R1 (a) is low to moderate: the month 3 and 6 stops measure it quickly.
- **The low cells: moderate to high that they are low.** Sponsorship at (c) and (d), acquisition, R6 and R7 have several base rates pointing the same way (F03 §3.1, §4.2; F09 §3; F01). Being wrong there means a fat-tail event, such as a viral repository.
- **R4 and R9: low,** on top of S1: they assume a product built and an adopter stream nothing yet shows.

### 5.3 Remaining biases

- **Survivorship** is adjusted for (§3), but the size of the cut is a judgement.
- **Publication bias.** Builders write posts and buyers rarely do (F10 §3), which may understate buy-not-build demand, pushing R1 and R4 down.
- **Anchoring on today's numbers.** If promotion works faster than assumed, every adopter-gated cell is too low (R3.7).
- **Services' (a)** may count buyers of generic Claude Code rollout, revenue only loosely tied to the suite.
- **Short horizon.** Healthchecks.io and Sidekiq took years; over five years R4 and R9 would look better.
- **Correlation.** Almost every route hinges on reach, which is why combinations sit only modestly above their best member.

---

## Open questions

1. **What promotion yields.** The month 3 and month 6 S1 checks give the maintainer's own number; re-estimate every route then.
2. **The maintainer's targets.** Replace the assumed €1,500 and €4,000 with the amounts that matter, and the hours budget with what is available; the cells move with both.
3. **The maintainer's network,** which decides R1 under S0.
4. **Direct costs in the EU.** Entity, insurance, a CRA opinion and an EE licence text have no sourced price (F07 §4.3, F08 OQ7), so (b) has no euro figure yet.
5. **Claude Partner Network for a sole trader** (F08 OQ4), and **Anthropic's roadmap**: approvals, audit or wider analytics in Claude Team would cut R4 and R9 (F06 OQ1, F09 OQ8).

## Fork verdict

Every cell here is Inference: a judgement anchored on the forks' sourced prices and precedents, cut for survivorship, with the step to DevScene (the paying share and services conversion) left for a real offer to measure. On a 60-hour monthly budget with sustained promotion, services (setup and pilots) is the strongest single route: about 40–60% for a paying customer and 14–26% for the assumed €1,500 a month within 24 months. A portfolio of services, training and sponsorship in the same hours, with the team tier built only when a client commits, reaches about 55–75% and 17–32%. The team tier and the hosted dashboard sit near 6–15% for any payer, and connectors, licence-required payment and private delivery near 2–9%, because each needs on the order of a hundred outside adopting teams. Sponsorship almost always brings something and almost never an income (1–3% at €1,500 a month), and acquisition and GraphScene scale features are near zero. Without promotion, most routes fall to roughly a third of those odds, and licence-required payment to about half. The first decision is therefore whether to spend about 35 hours a month on reach, tested by the month 3 and month 6 checks, then the rescaled month 12 stop. Confidence is moderate on the order of the routes and low on every income-level number.

## Review response

Review: `reviews/12-revenue-odds.md` (FAIL). Each finding was checked against the forks before it was applied.

| Finding | Result |
|---|---|
| MF1 verdict misstates the table | **Applied.** Verdict now gives R4 and R9 near 6–15% and R5, R7, R8 near 2–9% (re-derived cells); "roughly a third, about half for R7" |
| MF2 (d) credited to the maintainer | **Applied.** No source sets either amount. Both are now this fork's Assumptions, with the arithmetic, and the maintainer is asked to replace them (OQ2) |
| MF3 no total effort budget | **Applied.** One table: S0 25 h, S1 60 h a month; each combination's split; fork 08's stops rescaled (month 3 about 20 conversations, month 6 proposal, month 12 repeat); S1's own month 6 stop. Splitting the budget lowered C5 and C3 |
| SF1 R1 c–d gap | **Applied.** Assumed pilot price €5,000–10,000, clients per quarter for (c) and (d), and the pipeline reason for the gap |
| SF2 confidence labels | **Applied.** Every S1 cell low; R1 (a) low to moderate; one list |
| SF3 ranking criterion | **Applied.** (c), then (a); R2 now above R3, R11 above R9 |
| SF4 survivorship not applied | **Applied.** Vibe Kanban, the two 2026 shutdowns, Toodles, core-js and the absent solo team-key seller cited; cuts stated and applied to every revenue route, most to R4, R7, R9 |
| SF5 R4 paying share | **Applied.** Labelled as F03's Inference from an Unverified per-user figure; per-team share likely higher, unsourced; both ranges shown, the per-team one as an Assumption |
| SF6 dropped caveats | **Applied** for €103, Speedshop, F06 §4, F07's $100 and OpenHands' funding |
| SF7 grouped cells | **Applied.** b, c, d split in every column |
| SF8 conditioning | **Applied.** One row in the frame; R6, R8, R10 marked "if pursued anyway", R12 a by-product |
| SF9 reach for audience-gated routes | **Applied** for R3, R4, R9, R11, with conversion rates marked as Assumptions |
| SF10 R2 reasoning | **Applied.** Explained (Valsorda-priced retainers, six-month terms); (c) kept at about half of (a) |
| SF11 C2 tier figure | **Applied.** Moved below the table, labelled threshold (a) |
| SF12 length and verdict | **Applied.** Verdict 8 sentences; "Leans on" lines merged into anchors; prose cut toward 4,000 words, tables excepted |
| NtH1–7 | **Applied** all: CI restores; F06 §4 and F10 §5.1 cites; "or no repeat retainer"; R5 month 9 stop; agent builder folded into R4; F11 OQ4 scoped to the Python packages; complement now "R1 and R11 under S0" |
