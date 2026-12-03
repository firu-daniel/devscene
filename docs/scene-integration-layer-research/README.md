# Scene integration layer research — synthesis

**Who reads this:** the maintainer deciding whether, how and for how long to try to earn from the Scene suite, and what GraphScene and the flow host need before #425's extraction (#497). **It owns:** the merged answer of twelve forks over three rounds; where forks disagree or a revision moved a verdict, and how that is resolved; the cross-fork risks; an ordered first plan with its effort budget, stop rules and decision points; one de-duplicated list of open questions. **It does not own:** the evidence. Every finding and number is cited to the fork section that holds it, and its sources are cited there. Nothing was re-researched.

## How this was researched

**Date and route.** All three rounds ran on **2026-11-29**, on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. A shared brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)) set the work. Round 1 ran forks 01–04, round 2 fork 05 and a first synthesis; after the round 3 rulings, forks 06–11 ran in parallel and fork 12 over all eleven. Every first review was **FAIL**; each fork answers its review in its `## Review response`; none had a second review.

| Fork | Round | Review (MF / SF / NtH) | Final state |
|---|---|---|---|
| [`01-graphscene-comparison.md`](01-graphscene-comparison.md) | 1 | [FAIL](reviews/01-graphscene-comparison.md) (1 / 10 / 4) | All applied but LlamaIndex nesting (Unverified) |
| [`02-flow-host-module-map.md`](02-flow-host-module-map.md) | 1 | [FAIL](reviews/02-flow-host-module-map.md) (3 / 7 / 6) | Applied, some in part |
| [`03-open-core-precedents.md`](03-open-core-precedents.md) | 1 | [FAIL](reviews/03-open-core-precedents.md) (3 / 9 / 4) | Applied, some in part; one NtH not |
| [`04-licensing-delivery-constraints.md`](04-licensing-delivery-constraints.md) | 1 | [FAIL](reviews/04-licensing-delivery-constraints.md) (3 / 7 / 4) | All applied but the EUIPO fee (Unverified) |
| [`05-free-paid-lines.md`](05-free-paid-lines.md) | 2 | [FAIL](reviews/05-free-paid-lines.md) (4 / 8 / 5) | All applied; partly superseded (§6) |
| [`06-suite-as-built.md`](06-suite-as-built.md) | 3 | [FAIL](reviews/06-suite-as-built.md) (3 / 9 / 4) | All applied |
| [`07-hosting-reconsidered.md`](07-hosting-reconsidered.md) | 3 | [FAIL](reviews/07-hosting-reconsidered.md) (3 / 11 / 5) | Applied; SF1 in part, SF8 not as worded |
| [`08-services-setup.md`](08-services-setup.md) | 3 | [FAIL](reviews/08-services-setup.md) (4 / 7 / 3) | All applied; verdict changed |
| [`09-acquisition.md`](09-acquisition.md) | 3 | [FAIL](reviews/09-acquisition.md) (3 / 6 / 3) | All applied |
| [`10-market-demand.md`](10-market-demand.md) | 3 | [FAIL](reviews/10-market-demand.md) (3 / 11 / 6) | All applied, plus R3.7 |
| [`11-relicensing-and-past-decisions.md`](11-relicensing-and-past-decisions.md) | 3 | [FAIL](reviews/11-relicensing-and-past-decisions.md) (2 / 14 / 5) | Applied; length in part |
| [`12-revenue-odds.md`](12-revenue-odds.md) | 3, last | [FAIL](reviews/12-revenue-odds.md) (3 / 12 / 7) | All applied |
| [`13-n8n-precedent.md`](13-n8n-precedent.md) | Added 2026-12-03 | No review | Single supervised pass; read under the 2026-12-03 rulings |
| Round 2 synthesis (this file's predecessor) | 2 | [FAIL](reviews/README.md) (3 / 7 / 6) | Its Must Fix points carry into this rewrite |
| This synthesis, first draft | 3 | [FAIL](reviews/README-round-3.md) (3 / 9 / 5) | See `## Review response` |

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a fork cites a source; its label carries over), **Inference** (this synthesis's own unless attributed), **Unverified** (as a fork marked it). **Lawyer** points need a lawyer before any licence, contract, sale or price. This is not legal advice. `12 → §3` means fork 12, section 3. **PTL** is `docs/paid-team-layer-research.md`; **Port** is `docs/second-runtime-port-decision.md`; **Walker** is `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`.

---

## Maintainer rulings (2026-11-29)

In full in `_brief.md` → `## Round 3 rulings`; they win over the earlier framing. **R3.1** the suite judged as built, the flow host as the bridge; **R3.2** DevScene as agent builder; **R3.3** PTL, Port and Walker reopened, hosting a risk, not a veto; **R3.4** relicensing possible; **R3.5** acquisition, paid setup, market demand; **R3.6** revenue first, with stop points; **R3.7** today's numbers reflect no promotion; **R3.8** judgemental odds per route. Still standing: any outcome is acceptable; Studio stays open source; Anthropic's terms bound paid features; released Apache-2.0 code stays free.

## Maintainer rulings (2026-12-03)

These win over every earlier ruling, decision and fork verdict that reads otherwise, in this folder, in `docs/paid-team-layer-research.md` and in `docs/ai-demand-research/`.

- **R4.1 The licence is the suite's current form, not a constraint on revenue.** Apache-2.0 is what the suite ships under today, not a settled choice. Any revenue route may assume whatever licence it needs for the code it sells. §5's facts stand: copies already received keep their Apache grant, and removing the repositories or rewriting their history stops further distribution from the maintainer's account without revoking those copies. They are not treated as a transition cost. New versions soon make past code worth little, and in an extreme turn the repositories can be removed and re-created under the new licence, history included. Where a fork or this synthesis ranks a route down because "anyone may take the last Apache commit", read it as a cost of the current licence, not a block on the route.
- **R4.2 Every decision is revisable, by one general rule.** When new evidence proves a revenue path, every prior decision that blocks it is dropped. This covers the 2026-11-24 decisions (PTL → `## Decision`) and the 2026-11-30 decision (`docs/ai-demand-research/README.md` → `### 8.4`). The 2026-11-30 closure of the governance key rested on one reason: under the current licence anyone can clone the repository, strip the key, repackage the product and resell it. If a governance or enterprise variant can still hold against that, the closure is reverted.
- **R4.3 A thought, not a ruling: pricing per run fits poorly.** Run length varies from minutes to hours. The roadmap's Task researcher and Multi-plan programs (`ROADMAP.md`) split one large task into several branches automatically, so one request would be billed as several runs, which adopters would find confusing or frustrating.

---

## 1. The answer in brief

### 1.1 Fork 12's odds

**Every cell is Inference**: fork 12's judgement, cut for survivorship, of P(threshold within the horizon | the route attempted from December 2026) at **S0** (25 route hours a month) or **S1** (60, adding 35 of promotion). Thresholds are fork 12's assumptions, not the maintainer's targets: **(a)** one paid invoice, **(b)** costs covered, **(c)** about €1,500 and **(d)** about €4,000 a month (`12 → ### The frame every estimate uses`). (b) sits between (a) and (c) in every row (`12 → §2`).

| Route | S0 24 m (a) | S0 24 m (c) | S1 12 m (a) | S1 24 m (a) | S1 24 m (c) | S1 24 m (d) |
|---|---|---|---|---|---|---|
| R1 Services: setup and pilots | 10–22 | 2–7 | 25–45 | 40–60 | 14–26 | 5–12 |
| R2 Retainers | 4–10 | 1–5 | 10–20 | 18–35 | 8–18 | 3–8 |
| R3 Training | 3–7 | ≤2 | 12–25 | 20–40 | 5–12 | 1–5 |
| R4 Governance team tier, self-run | 1–5 | ≤1 | 3–8 | 6–15 | 2–5 | ≤2 |
| R5 Paid connectors alone | ≤2 | ≤1 | 1–4 | 3–9 | ≤2 | ≤1 |
| R7 Licence-required payment | 1–4 | ≤1 | 1–5 | 3–8 | ≤2 | ≤1 |
| R8 Private delivery (if pursued anyway) | 1–2 | ≤1 | 1–3 | 2–7 | ≤2 | ≤1 |
| R9 Hosted run-analytics dashboard | 1–5 | ≤1 | 3–8 | 7–15 | 1–3 | ≤1 |
| R10 Other hosted (if pursued anyway) | 1–3 | ≤1 | 1–4 | 3–10 | 1–3 | ≤1 |
| R11 Sponsorship | 10–25 | ≤1 | 30–50 | 45–65 | 1–3 | ≤1 |
| R6 GraphScene scale (if pursued anyway) | ≤1 | ≤1 | ≤1 | 1–3 | ≤1 | ≤1 |
| R12 Acquisition (by-product)\* | ≤1 | — | ≤1 | 1–3 | — | — |
| R13 No monetisation | unsolicited sponsors only: R11 under S0 | | | | | |

\* R12's threshold is "any sale", not (a).

| Combination, S1 (route-hour split) | 12 m (a) | 24 m (a) | 24 m (c) | 24 m (d) |
|---|---|---|---|---|
| C1 Services + sponsorship (22 h, 3 h) | 35–55 | 50–70 | 14–27 | 5–12 |
| C2 Services, then team tier on request (25 h) | 25–45 | 40–60 | 15–28 | 6–13 |
| C3 Services + training (13 h, 12 h) | 30–50 | 45–65 | 16–30 | 6–14 |
| C4 Dashboard + team tier (25 h) | 3–9 | 8–18 | 2–6 | ≤2 |
| C5 Services + training + sponsorship, tier on request (12 h, 10 h, 3 h) | 40–60 | 55–75 | 17–32 | 6–14 |

Source: `12 → §2`, `§4`. The odds of earning nothing within 24 months are about 25–45% under C5 and S1, and about 60–80% under S0 with R1 and R11 (`12 → §4`). Every S1 cell is low confidence (`12 → §5.2`).

### 1.2 What the evidence indicates, and what it does not settle

**Strongly indicated**, with the forks' confidence:
- The flow host cannot be the closed part; a closed bridge survives only as new code delivering the team layer (high on the repository facts, `02` verdict; Inference, `06 → §6.2`).
- Relicensing reaches future versions only (high, `11` verdict).
- Hosting that holds code or credentials is "not plausibly 'the one thing that earns'" for one person (moderate, `07 → §7`).
- Acquisition is a by-product, not a plan (moderate to high, `09` verdict).

**Not settled:** whether any team pays DevScene for anything, the gap every route names (`12 → How this was researched`); what promotion yields (R3.7; `12 → §5.3`); and no monetisation, whose "cannot decide" stands because the odds are low, not zero (`12 → R13`).

**Fork 12's reading (Inference):** selling the maintainer's time is the only route with about even odds of a customer and a minority chance of part-time income within two years, and only with sustained promotion. (`12 → §5.1`). The first decision is whether to spend about 35 hours a month on reach (`12` verdict).

---

## 2. GraphScene and the flow-host split (#425)

**GraphScene.** 4,881 source and 9,142 test lines, one caller (`01 → §1`). Ahead on checked graph files and review rounds; behind on data state, fan-out, subgraphs and history (`01 → §4`). Microsoft Agent Framework is the closest competitor; the standalone audience is "probably small to none" (`01 → §7`, verdict). Gaps (`01 → §5`, weights Inference): **adopt** a SQLite store with history, an event callback, a Windows lock, a Mermaid renderer, a function-node executor; **build later** replay, subgraphs, dynamic fan-out, Postgres; **out of scope** typed data state, a debugger UI, token streaming. The first four adopt rows serve DevScene, TraceScene and Studio; the function-node executor removes "the largest first-hour friction for a non-agent adopter" (`01 → §5`), so it is growth work (§9).

**The split** (`02 → §2`, `Counts`). Of 42 modules, 1 is generic, 6 split out a small generic mechanism, 35 are DevScene's own: about 300 lines (5%) move (Inference). Moving: `host/session_process.py`, `run_control.py`'s file signals and counter, `refusals.py`'s lock, the side-store pattern; an executor record on `Launch` / `NodeResult` replaces `node_sessions.py`'s pairing. Everything else stays. Paid script drivers fold into R7 (`12 → §1`), so #425's headless default stands unless the maintainer rules otherwise (Inference).

---

## 3. The suite as built, and the bridge

**What changes from round 2.** Round 2 ruled the closed bridge out because the flow host held no integration (`05 → §3.2`). Under R3.1 the bridge holds the links, so that ground falls; the others stand (free engine, Apache code, weak enforcement). The verdict moves to **"possible only as a split"**: a free run host plus a separate bridge package of new code (Inference, `06 → §1`).

**What only the bridge gives** (`06 → §3.1`): for one person, traces, retrieval over past runs, cost by phase, one pane in Studio (B1–B4); for a group, the same across repositories and members, and policy gates written to audit (B5, B6). No self-run product checked charges for single-person links, though hosted vendors do, and no vendor closes links between its own open packages (`06 → §3.2`; `03 → §1.2`). Group features are gated almost everywhere. So the bridge is **the team layer's delivery vehicle, not a separate paid line** (Inference, `06 → §6.2`).

**Paid candidates, ranked by gating evidence** (`06 → §6.3`; ranking Inference):

| # | Candidate | Charged for by | Weakness |
|---|---|---|---|
| 1 | Audit | Linear, Langfuse, Claude, Cursor, n8n top tiers; GitLab Premium | GitHub's basic audit log is free; records are files a fork can read |
| 2 | Approvals before a run | GitHub Enterprise, GitLab Premium | GitHub Enterprise has environment approvals |
| 3 | Budgets per member, repository | Claude, Cursor Enterprise, OpenHands Teams | Anthropic's spend limits cover part |
| 4 | Jira, Linear, Slack integrations | OpenHands Teams | Not built; adopters' systems unknown |
| 5 | Cross-repository, cross-member analytics | GitLab, Linear, Cursor mid tiers | Anthropic bundles member analytics |
| 6 | Permission-carrying RagScene connectors | Onyx Business, $20 a user | Onyx's MIT edition has the connectors |

The gating "shows what customers accept paying for, not that a solo maintainer's module would sell" (`06 → §4`).

**Agent builder (R3.2).** DevScene is partly one (Inference, `06 → §5.1`). A builder adds no new self-run line but might raise the governance price: n8n's self-hosted Business is €667 a month against OpenHands Teams' $500, one data point each (`06 → §5.3`).

---

## 4. The routes, at equal scrutiny

### 4.1 Market demand, and R3.7

Claude Code passed a $2.5 billion run-rate, more than half enterprise, and the largest users built their own harnesses; DevScene answers only one of their reasons, process fit, in part (`10 → §2`, `§3`). Platform and funded vendors serve the rest; the free niche is crowded; Vibe Kanban, used daily by thousands, shut because "we couldn't find a business model" (`10 → §5`). No solo maker was found selling a harness licence or team key; Builder Methods sells a $299-a-seat training membership beside a free method (`10 → §5.4`). **Fork 10:** "demand exists but is served by funded competitors, platform vendors and in-house teams" (`10` verdict).

**R3.7.** Today's 2 stars and 596 npm downloads in 16 days set the starting audience, not a ceiling; reach is untested (`12 → How this was researched`; `10 → §9`). Fork 12 prices promotion as S1 with its own stop (§9).

### 4.2 Services, retainers and training (R1–R3)

**For.** No paid code, nothing to enforce, the suite stays open, trying is cheap; authorship is the moat (`08` verdict; Inference, `08 → §4.4`). Priced precedents: Valsorda's six five-figure yearly retainers (`08 → §1.1`); Speedshop at $3,000 a month, 41 businesses since 2024; a Claude Code course from £4,800 for 21 hours (`08 → §3.1`). R1 has the best (c) of any single route (`12 → §5.1`).

**Against.** Valsorda is the one solo maintainer documented earning from services on his own tool, selling maintenance, not setup; no services failure was documented, so the record is survivors only (`08 → §1.1`, `§1.3`). Every earner had an audience first; none started from 2 stars (`08 → §2`). No outside adopter, no measured time saved, and generic Claude Code rollout is already sold (`08 → §4`). Hours cap it: 1,000 billed hours at €103 gross about €103,000 a year (`08 → §5.1`). Paid setup may bring CRA duties (Unverified, Lawyer, `08 → §4.3`).

**Build cost.** No code: an offer page, outreach, an entity, contracts, a CRA opinion, none priced (`08 → §5.3`).

### 4.3 Governance team tier, self-run, EE licence (R4)

**For.** Audit, approvals, budgets and fine permissions are the most consistently gated features (`06 → §4`). It meets every constraint, the one-way dependency kept by entry points and an import-linter contract (`04 → §4.2`). OpenHands Teams sells self-hosted governance at $500 a month for 10 users (`10 → §7`). Of the forms that fit a module in this repository, only an EE or commercial licence charges internal team use (`11 → §3`).

**Against.** A renamed fork may rewrite it against the Apache seams, so it is protected only by being first and better (Inference, `05 → §3.1`). OpenHands' price rests on 94,533 stars and about $24M raised (`10 → §7`); Claude Team already gives spend controls and member analytics (`06 → §4`). PTL's risk of a free core doing all a team needs "weighs more under R3.6" (`11 → §4.1`). Team runs on Pro or Max logins strain "ordinary, individual usage" (`04 → §4.6`). (c) needs about 3 teams at $500 a month, from an assumed 60–300 multi-member adopters; there are none outside (Assumption, `12 → R4`).

**Build cost.** Seams, `team` verbs, a key, an EE text with a lawyer (`05 → §2`).

### 4.4 Hosting (R9, R10)

**For.** Two small cases lived on hosting open source: Healthchecks.io, one person, $14,043 MRR; Plausible, four people, $1M ARR (self-reported, `07 → §3.3`). A Messages API product may bundle tokens (`07 → §5`). Hosted agents have willing payers (`07 → §7`).

**Against.** Anything running Claude Code, every DevScene flow included, may charge only for its own layer (Inference, `07 → §5`). A processor carries GDPR's burden of proof and may be liable for the entire damage (`07 → §4.2`). A stolen control-plane credential starts runs across all customers, and one person offers best-effort support (`07 → §4.3`). Client-side encryption strips what traces and stores would be paid for (`07 → §4.5`).

**The one surviving shape** (`07 → §8`, Inference): a push-only run-analytics dashboard, holding no credential, code or prompt, the hosted form of the paid cross-repository analytics. Build 10–15 days plus 3–5 for legal and billing, then 2–4 hours a week; "about $100 a month flat", "for comparison only"; stop after six months live with no payer, or about 30 working days. (c) needs about 15 paying teams (`12 → R9`). **Other hosted shapes (R10)** are not costed and not attempted; their gap, operator risk, is one no test with companies closes (`07 → §7`; `12 → R10`).

### 4.5 Licence-required payment and private delivery (R7, R8)

**How it could work at all** (`04 → §2.1`, `§2.2`). Future versions move to BSL 1.1 with an individual grant, PolyForm Noncommercial, PolyForm Small Business above its threshold, an EE or a commercial licence. FSL, PolyForm Internal Use, SSPL and Sustainable Use cannot charge internal team use; ELv2 and FCL charge only key-gated features (Inference on licence texts). No one else's consent is needed (`11 → §1`). But anyone may take the last Apache commit, rename it and give it away for ever. A forker of a new version breaches the licence, yet the levers are weak: a DMCA notice per fork, an unregistered trademark, thin damages; internal use is invisible. Neo4j's case ran from 2018 to at least 2024 and recovered $597,000 plus interest (`03 → §2.3`). So it works only on companies that pay once asked (Inference, `05 → §3.10`).

**For.** Three .NET relicensings are installed in volume, revenue unpublished (`03 → §2.2`). CockroachDB enforces a free tier with required telemetry (`11 → §2.4`).

**Against.** PySimpleGUI got "only a handful of paid licenses" from large companies (`03 → §4.2`); no solo team-key seller was found (`10` verdict). Protection over agent-written code is unsettled (`11 → §2.2`). It costs adoption while adoption is the bottleneck (`12 → R7`). Build cost: relicensing, a key, a lawyer (`05 → §2`).

**Private delivery (R8)**, R4 as a private package, stops casual free-riding better, but buyers cannot audit before paying, and it adds two release trains (`04 → §3.2`, `§3.3`). It waits for measured leakage; there is none (`12 → R8`).

### 4.6 Sponsorship and donations (R11)

**For.** Near-zero cost, and any sponsor counts for (a) (`12 → R11`). Organisations gave nearly 40% of Sponsors money in 2022; stars help a project get chosen (`03 → §3.1`, `§3.3`). Forks that keep the name show "forked from" upstream, the mechanism behind "visible forks are promotion", though no study measures its effect; renamed forks compete for attention (Inference) (`03 → §3.3`).

**Against.** About $1,430 per Sponsors recipient cumulatively since 2019, skewed (Inference on Documented figures); PySimpleGUI about $150 a month at peak (`03 → §3.1`). core-js's requests were ignored at 250 million downloads a month (`08 → §1.3`). Large "sponsorship" incomes were products or retainers sold through the button (Inference, `03 → §3.2`). (c) needs about 300 steady €5 sponsors (Assumption, `12 → R11`). Above-cost donations may be commercial under the CRA (Unverified, `05 → §2`). Build cost: none.

### 4.7 Acquisition (R12)

**For.** Fit exists on paper: Conductor, orchestrating Claude Code and Codex sessions, bought by Meta (Unverified); DX, developer-productivity measurement, about $1B, whose shape run analytics plus the team layer shares (`09 → §1.2`, `§1.3`, `§3.1`). Staying acquirable costs nothing (`09 → §5`).

**Against.** Every precedent had millions of users, a credentialed team, customers or a dependent buyer; DevScene has none (`09 → §3`). Zero profit sells for zero at marketplaces' median 3.9× (`09 → §1.4`). Acqui-hires usually close the product, and the likeliest buyer can build instead (`09 → §1.2`, `§3`). The IP is uncertain (§5). Fork 09: a by-product, dropped as a reason to continue when the other routes stop (`09 → §5`).

### 4.8 No monetisation (R13)

**For.** It frees 25 hours a month under S0, 60 under S1 (`12 → ### One effort budget`), with no legal, entity or support load; every stop rule lands here (`12 → R13`). Paying shares are thin: "a small fraction of 1%" (Inference from an Unverified figure, `03 → §4.3`).

**Against.** Sidekiq Pro sold about 140 copies at $500, about $70,000, in its first year (`03 → §4.1`). Fork 12 puts several thresholds clearly above zero (`12 → §2`). "Cannot decide" stands until a real offer is made (`05 → §3.9`).

**Under every route** today's Apache code stays free under any name but "DevScene" (`04 → §1`). Under R4.1 that is a cost of the current licence, not a block on any route.

---

## 5. Relicensing, and the clean-IP question

- **Cannot** take back any copy received: the forks, npm 0.7.x, npmmirror and unknown clones stay Apache. Rewriting history, going private, deleting or re-seeding achieve nothing legally, and no precedent did it (`11 → §2.3`, `§2.4`).
- **Can** relicense every future version now, with no rewrite, because no outside code is merged (`11 → §1`, `§2.1`).
- **What this means for revenue (R4.1):** neither point blocks a route. Copies already out lose value as new versions move on, and the maintainer may remove and re-create the repositories under a new licence in an extreme turn.
- **Window:** a change for the Python packages' future versions is cheapest before the npm release that first ships them; later it is still possible, at more cost (`11 → §2.3`).
- **AI authorship.** Much of the code is agent-written under the maintainer's identity (Inference). In the US, *Thaler v. Perlmutter* stands after certiorari was denied on 2026-03-02; AI-assisted work is undecided; Anthropic's terms settle who holds rights, not whether they exist (`11 → §2.2`). This weakens restrictive licences, not Apache: it weighs most on "the relicensing and EE routes" (`09 → §4`), and by extension on R8 (Inference), least on an acqui-hire.

---

## 6. Where forks disagree, and moved verdicts

| Point | Conflict | Resolution |
|---|---|---|
| Closed bridge | 05: ruled out. 06: possible as a split | **06 wins under R3.1**; what survives is the team layer, delivered by a bridge package (`06 → §1`, `§6.2`) |
| The dashboard | 06: nothing paid until a team asks. 07: a six-month hosted test | **Same paid line** (`07 → §6`); the conflict is sequence. Fork 12: a mock with a prepay link, built only on three commitments (`12 → R9`) |
| Commit count | 09: 308. 11: 300 | **Both right:** 300 at `39db386a`, 308 at the branch tip (`11 → §1`) |
| Fork 05 | No-hosting and showcase criteria | **Superseded in part** by R3.3 and R3.6; options 5 and 6 fold into R7 (`12 → §1`) |
| PTL F2 | 07: "too broad". 11: "holds, sharpened" | **Both:** Messages API products may bundle tokens; Claude Code products may not (`07 → §5`) |
| Agent builder | 09 quotes 06: "not an agent builder". 06's final: "a partial yes" | **06's final text wins**; the quote predates its revision. 09's verdict rests on users, so it stands |
| Stop rules | 08: months 3, 9, 12–15. 10: stop paid-line work with no committed pilot in about three months. 12: months 3, 6, 12 for S1 | **12 governs S1.** Fork 10's stop 2 is an outcome stop, applied as R4's test; its stop 3 becomes S1's adopter check (`12 → R4`, `### One effort budget`). S0's schedule is derived from 08 (§9) |
| Growth work | 06: keep building the adopt rows; drop the growth list at a demand probe or a fixed date after the first release carrying the flow host. 10: stop growth features if no outside repository adopts | **Split by who is served:** rows DevScene uses continue as upkeep; work only outside adopters need waits under both stops (`06 → §6.4`; `10 → §9`; `01 → §5`) |

---

## 7. What changes in earlier documents

The upkeep track's worklist; the full status list is `11 → §5`.
- **PTL.** Open again, as preferences: no hosted products (reopened only for the push-only dashboard, `07 → §8`), governance as the only paid line, services first, the delivery order, the suite wholly open, the showcase rationales. F2 holds for anything running Claude Code and is too broad for Messages API products (`07 → §5`). Narrowed: keys free at first; F5's sole copyright (protectability open) and "a CLA first"; PolyForm Small Business. Falls: FSL and Sustainable Use as enforcement leads.
- **Port.** `## 2.` Narrowed (Microsoft Agent Framework is the closest competitor); `## 3.` holds for DevScene, not adopters; `## 4.` Narrowed for a paid team tier, which would route through API keys anyway; `## 5.` Superseded by #495 and #425's default, not shown wrong. Add why GraphScene, not LangGraph (`11 → §4.2`; `01 → §6`).
- **Walker.** All three decided points hold; the host is the free engine, so it cannot be the closed part (`11 → §4.3`).

---

## 8. Risks

- **Demand is unmeasured** for every paid route, and reach is the common factor, so routes fail together (`12 → §5.3`).
- **Platform risk:** approvals, audit or wider analytics in Claude Team would cut R4 and R9 (`10 → §7`; `12` OQ5).
- **Effort with no return:** the free packages are most of the work and earn nothing either way (`06 → §6.4`).
- **No registered trademark,** the only lever that also binds Apache forks (`04 → §2.2`).
- **Bias in the odds:** a judged survivorship cut, publication bias, and a two-year horizon that disfavours slow routes such as Sidekiq's (`12 → §5.3`).

---

## 9. What to do first

Revenue first (R3.6). Steps 1–3 start in month 0; step 4 is tied to the release; steps 5–6 follow test results. The upkeep track runs in parallel, outside the route hours.

| # | Step | Source | Exit criterion |
|---|---|---|---|
| 1 | **Maintainer decision:** income targets replacing €1,500 and €4,000, monthly hours, S0 or S1 | `12` OQ2, verdict | A recorded budget |
| 2 | **Promotion (S1 only, 35 h a month):** an article every two weeks, a monthly public run report, a Show HN at a release, outreach to about 10 Claude Code teams a month | `12 → ### One effort budget` | The month 3 and month 6 checks below |
| 3 | **Cheapest tests, from month 0**, in the 25 route hours: an offer page for setup and one free pilot for a case study, sent to a fixed list of Claude Code teams; a Claude Partner Network application; one priced half-day workshop; a retainer offered after each pilot; in every conversation, a letter of intent for audit and approvals, a commercial licence, the team's tracker; sponsor tiers, kept below cost until a lawyer reads the CRA | `08 → §5.3`; `12 → §3` | Conversations, proposals, bookings and answers recorded |
| 4 | **Licence decision for `graphscene/` and `devscene-flow-host/`**, before the npm release that first ships them, on a date the maintainer sets: either hold that release until the month 3 check, or record "Apache for now", since future versions can still change later at more cost. Add licence metadata; a CLA or DCO before the first merged outside contribution | `11 → §1`, `§2.1`, `§2.3`; `12 → R7` | A recorded licence per package |
| 5 | **Dashboard mock**, if step 3 finds multi-repository teams: from the 96 run records, with a prepay link | `12 → R9` | Three commitments within two months, or dropped |
| 6 | **Build paid code only on commitment:** the team tier after one, the dashboard after three, a relicense after a written yes; then the Lawyer and SignPath questions | `12 → R4`, `R7`, `R9`; `12 → §4` (C2) | A named paying team behind each build |
| — | **Upkeep, in parallel:** #425's split; the adopt rows DevScene uses (SQLite store, event callback, Windows lock, Mermaid); correcting PTL and Port (§7); documenting the human contribution to agent-written code. These pay off "either way" | `01` verdict; `06 → §6.4`; `09 → §5` | The flow host's suite passes after the move |

**The effort budget** (arithmetic on fork 12's and fork 08's figures; Inference):

- **S0:** 25 route hours a month; to the month 15 stop, 25 × 15 = 375 h.
- **S1:** 25 route plus 35 promotion = 60 h a month; to the month 12 stop, 60 × 12 = 720 h.
- **S1 dropped to S0 at month 6:** 60 × 6 + 25 × 9 = 585 h to month 15.

Fork 08's own selling cap is about 200 hours over nine months (`08 → §5.3`). The mock and builds come out of the route hours: the dashboard takes about four to six months of them (`12 → R9`), the tier only after a client commits (`12 → §4`). Paid delivery sits outside. So does the upkeep track, which no fork sizes beyond about 300 moved lines (`02` Counts); the step 1 hours must cover both.

**Stop rules** (proposals, Inference; the clock counts from the start of route work and does not restart on a drop to S0):

| Check | S1 (`12 → ### One effort budget`) | S0 (derived from `08 → §5.3`, as `12` defines S0) |
|---|---|---|
| Month 3 | About 20 qualified conversations; fewer, change the channel once | About ten; fewer, move to S1 or stop (S0 has no channel to change). The count depends on the maintainer's network (`12` OQ3) |
| Month 6 | No signed proposal: stop or re-scope the paid route. One outside adopter or the month 3 count, or drop to S0 | — |
| Month 9 | — | No signed proposal: stop or re-scope |
| Month 12 (S1) / 12–15 (S0) | No second paying client or repeat retainer: stop | The same |

**For both:** fork 12's per-test stops for the workshop, retainer, team tier, connectors and dashboard (`12 → §3`; `07 → §8`), and, at any point, client work taking more from the suite than it returns (`08 → §5.3`). **Growth work** for outside adopters (the function-node executor, publishing the extraction, GraphScene scale, RagScene beyond today's retrieval, connectors, TraceScene beyond a local view, Studio beyond v1, a builder host) waits until a team asks. It is dropped at fork 06's milestone, a demand probe or a fixed date after the first release carrying the flow host, or if no outside repository adopts, keeping DevScene as the maintainer's own tool (`06 → §6.4`; `10 → §9`).

**Decision points:** step 1; step 4's release date; months 3, 6, 9 and 12–15; each build in step 6. Every stop ends at R13 with the suite free, which the framing accepts.

---

## 10. Open questions

1. **Demand:** will any team pay for setup, a retainer, a workshop, the team tier or the dashboard; do "too small to build, too particular for a vendor" companies exist; do the vendors' pieces satisfy them? 03 OQ1; 06 OQ1; 07 OQ6; 08 OQ1; 10 OQ1–3.
2. **Reach:** what promotion yields; a reference pilot; a before/after measure buyers accept; adopters' trackers; DevScene inside `claude-code-action` or gh-aw. 03 OQ3; 08 OQ5–6; 10 OQ4; 12 OQ1.
3. **The maintainer:** income targets, hours and network; trademarks; the GitHub Archive Program; one bridge package or two; a usage threshold for acquisition's stop. 04 OQ6–7; 06 OQ4–5; 09 OQ7; 11 OQ5; 12 OQ2–3.
4. **Licences (Lawyer):** EE or commercial text; key removal as circumvention; relabelled history; protectability of agent-written code; AI warranties; a CLA or DCO; `psycopg`'s LGPL. 04 OQ1–2; 09 OQ5–6; 11 OQ1–2, OQ6.
5. **CRA and PLD (Lawyer)** for paid setup, above-cost sponsorship, a paid module, a hosted dashboard. 04 OQ3; 07 OQ1, OQ4; 08 OQ2.
6. **Anthropic:** Commercial Terms around `claude`; team runs on Pro or Max; stored OAuth tokens; "Non-commercial use only"; the Partner Network for a sole trader. 04 OQ4; 07 OQ2–3; 08 OQ3–4.
7. **SignPath** beside a source-available module, or for selling signed binaries or support; direct costs in Romania. 04 OQ5; 06 OQ2; 07 OQ5; 08 OQ7; 11 OQ7; 12 OQ4.
8. **GraphScene and the flow host:** hands-on checks of the comparable libraries; outside users of a checked graph; the executor record, side store, fan-out, POSIX-only runner, generic part's size, a Postgres store; posting run records without free text. 01 OQ1–4; 02 OQ1–5; 04 OQ8; 07 OQ7.

The forks' remaining market checks stay in 06 OQ3, 07 OQ8, 09 OQ1–3 and OQ8, 10 OQ5 and 12 OQ5.

---

## Review response

Review: `reviews/README-round-3.md` (FAIL: 3 MF, 9 SF, 5 NtH). Each finding was checked against the forks before it was applied.

| Finding | Result |
|---|---|
| MF1 §9 order | **Applied.** Budget decision first; a promotion step and the tests from month 0; the licence tied to the release the maintainer schedules (`11 → §1`), with "hold the release" or "Apache for now" (`11 → §2.1`, `§2.3`); #425 and the document fixes as parallel upkeep, citing `01` verdict and `06 → §6.4` |
| MF2 effort budget | **Applied.** Budget lines with the arithmetic (375 h, 720 h, 585 h for a drop at month 6); fork 08's 200 h cap; mock and builds placed inside the route hours (`12 → R9`, `§4`); upkeep outside, unsized |
| MF3 S0 stops | **Applied.** Derived S0 schedule (months 3, 9, 12–15), the per-test stops for both, the clock rule; the broken sentence removed |
| SF1 odds columns | **Applied.** S0 24 m (c) column added (checked against `12 → §2`); the (b) line added |
| SF2 "None of it exists" | **Applied.** Dropped from Against; the cost stays in Build cost |
| SF3 "Settles" | **Applied.** Headed "Strongly indicated", each with the fork's confidence; 07's own wording used |
| SF4 Port `## 4.` | **Applied.** Narrowed, with fork 11's reason |
| SF5 licence sort | **Applied.** §4.3 follows `11 → §3`; §4.5 gives fork 04's full can / cannot lists, ELv2 and FCL key-gated only |
| SF6 stop-rule row | **Applied.** Fork 10's stops restated as fork 12 maps them; fork 06's milestone added to the growth stop; a growth-work row added |
| SF7 split step 1 | **Applied.** DevScene-serving adopt rows in upkeep; the function-node executor and publishing the extraction under the growth stop (`01 → §5`) |
| SF8 sponsorship, R13 | **Applied.** "Forked from" mechanism, unmeasured (`03 → §3.3`); R13 frees 25 or 60 hours |
| SF9 length | **Applied in part.** All listed cuts made, but the rulings section is kept as one paragraph rather than a bare pointer, because the brief for this synthesis requires a `## Maintainer rulings` section summarising R3.1–R3.8. The body is about 5,300 words by `wc -w`, about 4,900 without table pipes; the added budget and stop tables, which MF2 and MF3 ask for, take back part of the saving |
| NtH1 R12 footnote | **Applied** |
| NtH2 PTL's free-core risk | **Applied** in §4.3 |
| NtH3 R8 extension | **Applied.** Fork 09's "relicensing and EE routes" quoted; R8 labelled Inference |
| NtH4 R10 cost | **Applied.** "Not costed; not attempted" |
| NtH5 free pilot | **Applied** in step 3 |
