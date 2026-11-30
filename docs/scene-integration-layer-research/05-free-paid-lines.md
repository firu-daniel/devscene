# Scene integration layer research — the free / paid lines, side by side

**Who reads this:** the maintainer choosing where, or whether, a free / paid line sits across the Scene suite (#497), and the writer of this directory's `README.md` synthesis. **It owns:** every option in #497 and in the brief's framing, and services (PTL option C), judged on the same criteria and the same evidence; which the evidence rules out, leaves open or cannot decide; how each line treats features not yet built; a re-check of `docs/paid-team-layer-research.md` and `docs/second-runtime-port-decision.md` against forks 01–04. **It does not own:** new outside evidence (forks 01, 03, 04 gathered it), the module classification (fork 02), licence text, prices, or a decision.

## How this was researched

- **Date and route.** 2026-11-29, round 2. Sources: the reviewed round 1 forks, cited **F01**–**F04** with section; their reviews; `docs/paid-team-layer-research.md` (**PTL**); `docs/second-runtime-port-decision.md`; issues #425 and #497; this repository at `39db386a`. No web page was fetched: the forks left no gap to fill. Read directly: `.github/FUNDING.yml` (`github: firu-daniel`); `gh api repos/firu-daniel/devscene`, which gave 2 stars and 2 forks on 2026-11-29; `schemas/devscene.config.schema.json:373-376`; `docs-retrieval-service/README.md:5-7` and `git ls-tree devscene--v0.7.1`.
- **Three kinds of statement**, as in PTL → `## How this was researched`. **Documented**: a fork, or a repository file, states it with its source; the fork's own label carries over. **Inference**: this fork's conclusion, or a fork's, which stays one. **Unverified**: as a fork marked it.
- **No new commercial number**; every figure is a fork's. No fork measured a paying share (F03 §4.3), so no option is ranked on revenue.
- **Criteria:** (a) what a team pays for; (b) what a solo developer gets free; (c) build and maintenance cost; (d) forking and renaming; (e) the public showcase; (f) the settled constraints: no hosting, Studio open, Anthropic's terms, released Apache code free, one-way dependency.
- **Grades.** "Ruled out": the option breaks a settled constraint or cannot deliver what it sells. "Open": the evidence neither proves nor refutes it; "weak" where known costs are high and no evidence supports it. Charging only future versions while released ones stay free is graded alike whatever code it covers.

---

## 1. Four facts every option meets

1. **Nothing in the flow host is an integration.** Of 42 modules, 1 is generic, 6 split a small generic mechanism out of DevScene parameters, and 35 are DevScene's own. A grep for retrieval, analytics, statistics, RagScene, TraceScene and run-summary terms in `devscene-flow-host/src` finds nothing. Every existing link between the packages is an open wire outside it: one MCP tool (`search_docs`), one JSONL manifest (`node-sessions.jsonl`, read by `run-analytics.sh`), files under `<stateDir>` (Documented, F02 §2, §4 and its review).
2. **The flow host is the free product's run engine.** Every semi-autonomous and autonomous planning run goes `flow-walker.sh` → `devscene-flow-walker`, with no bash fallback on `dev`. The script driver, `devscene-planning-driver`, is opt-in: `scriptDrivenPlanning` defaults to `false` (Documented, F02 §3; `schemas/devscene.config.schema.json:373-376`). #425 plans for the graph driver to become the headless default, while terminal-started flows keep an orchestrator session that calls `flow-walker.sh` (#425 → **Script-driven autonomous flow**).
3. **What is public stays free under any name but "DevScene".** Apache-2.0 §2's grant is irrevocable; it covers `dev` as it stands, GraphScene and the flow host included, not only 0.7.x on npm. §6 grants no trademark (Documented, F04 §1). 0.7.1 also carries a 629-line bash walker over a format-1 graph that a fork could revive (Documented, F02 §3).
4. **Enforcement against a renamed free copy is weak for a solo maintainer.** Private use inside one company is invisible without phone-home; the one documented redistributor case (Neo4j) ran from 2018 to at least 2024 and recovered $597,000 plus interest. What enforces is the buyer's compliance, the trademark and the next version (Inference, F04 §2.2, on Documented sources; F03 §2.3).

---

## 2. The comparison

| # | Option | (a) Team pays for | (b) Solo gets free | (c) Build / maintain | (d) Fork / rename | (e) Showcase | (f) Constraints | Grade |
|---|---|---|---|---|---|---|---|---|
| C | Services: support, onboarding, setup (PTL option C) | the maintainer's time and accountability | everything | time per customer; no paid code | a fork can sell services too, not under the name | maximal | met; CRA status of paid support Unverified | **Open**, demand unmeasured |
| 1 | Governance-only team layer, EE folder (PTL, 2026-11-24) | multi-member policy, approvals, combined analytics, budgets, audit | everything one person needs | new code: seams, `team` verbs, key, EE text with a lawyer | `ee/` patchable, against the licence; rival rewrite from Apache seams lawful | public, but the folder is source-available | met | **Open** |
| 2 | Integration layer closed (flow host as the bridge) | links that do not exist | a DevScene whose planning runs fail | revert or duplicate the engine | today's host stays Apache | removes GraphScene's only user | released host cannot be closed; one-way rule breaks | **Ruled out as framed** |
| 3 | Split: basic integration free, deeper paid | cross-repository analytics, TraceScene over runs, tuned RagScene | the open wires | new code reading open formats | anyone can write the same against the wires | as option 1 | met if new code in a separate package | **Collapses into 1**; connectors open, unevidenced |
| 4 | Private delivery, source to payers (option B) | any new private package | today's Apache code | two release trains, access admin, trials | a licensee can leak; contract binds | private code invisible | met for new code only | **Open, as a later fallback** |
| 5 | Solo on orchestrated path, teams on script drivers | future script drivers | orchestrator session over `flow-walker.sh` and GraphScene | free path already maintained; drivers paid | planning driver Apache; a fork can write drivers | GraphScene stays in the free path | met for new drivers; Anthropic question sharper | **Open, weak** |
| 6 | Sub-package wiring team-only | wiring of retrieval, statistics, analytics in future versions | the packages, and 0.7.x with its wiring | cut retrieval's TS backend out of `cli/`; key check | 0.7.x keeps the wiring free | reads as features taken back | met for future versions only | **Open, weak** |
| 7 | Other parts as packages; future features | nothing new | stand-alone packages | per-package release and licence metadata | already Apache | widens it | met | **Open, as free packages** |
| 8 | Customer-run Postgres for GraphScene / RagScene | a store DevScene does not need; an index already free | the stores | locks, migrations, PG 15–19 CI | a fork may write its own against the open protocol | neutral to positive | hosting clear if customer runs it | **Ruled out as paid**; free, later |
| 9 | No workable monetisation | — | everything | none beyond the suite | none | maximal | met | **Cannot decide** |
| 10 | Everything open, licence requires team payment | permission to use future versions | depends on the grant | relicensing, key, lawyer | Apache versions forkable for ever; new ones only by breach | code visible, not OSI | met for new versions; Studio and GraphScene questions | **Open, weak** |
| 11 | Everything free, Sponsors and donations | nothing required | everything | none beyond the suite | renamed forks compete; named forks link back | maximal | met; above-cost donations Unverified under CRA | **Open**; pocket money on the evidence |

Services combines with every row except 9; sponsorship (11) combines with every row.

---

## 3. Per option: grounds and grade

### C. Services (PTL option C)

- **For.** No paid code, nothing to enforce or close; a fork can sell services too, not as "DevScene" (Inference). PTL put it first because requests show which team features matter (PTL → `## Delivery options`). The one documented sponsorship-scale income of a solo developer-tool maintainer by contract is Valsorda's: six yearly retainers "in the five-figures range" (Documented, F03 §3.2), which F03 §5.3 equates with option C.
- **Against.** The large earners "had an audience first" (Inference, F03 §3.2); this repository has 2 stars. No fork measured demand for support (F03 open question 1). Under the CRA, "charging a price for technical support services" can make supply commercial; sources disagree (Unverified, Lawyer, F04 §5.1).
- **Grade.** Open, with demand unmeasured. It is the cheapest probe of demand, not evidence of it.

### 1. Governance-only team layer

- **For.** Self-run precedents mostly sell governance: SCIM, audit, retention, SSO (Documented, F03 §1.2). It meets every constraint, the one-way rule kept by a plug-in point and an import-linter contract (F04 §4.2).
- **Against.** None of it exists (PTL → `### F5`). A renamed fork may lawfully write its own against the Apache seams and committed `run_analytics/` files (Inference, F04 §4.2, F02 §4), so the paid part is protected by being first and better. The EE folder is source-available, "never … 'open source'" (PTL decision 4), part of outcome 10's label cost. No fork supplies demand; PTL's warning stands that a free core doing what a team needs loses more than piracy. Anthropic: team-scale unattended runs on members' Pro or Max logins strain "ordinary, individual usage", so a team tier should document API keys or cloud credentials (Documented clause, Inference application, F04 §4.6).
- **Scale and reliability.** F03 §1.2 lists a third kind of self-run paid feature: scale and reliability (Sidekiq), whose Enterprise "paid for itself by cutting one $250-a-month dyno" (F03 §4.1). The nearest DevScene candidates are per-repository budget caps and concurrency control (roadmap #21), which PTL already counts as team features. No fork evidences that they save a team money.
- **Grade.** Open.

### 2. The integration layer closed

- **Grounds.** Nothing exists to buy (fact 1); closing the host closes the engine (fact 2); today's host stays Apache (fact 3). The host's own rule sends any other integration to its own `devscene`-prefixed package (Documented, `devscene-flow-host/README.md:7`; `.claude/context/conventions.md:51`), and the one-way rule cannot hold if the free core's engine is the paid part. A split host is option 3 by another name. The flow host and its graph are GraphScene's only real adopter in public view (Inference, F02 verdict).
No vendor was found closing the links inside its own open stack; Grafana ships links to its own backends free and sells third-party connectors (Documented, F03 §1.2).
- **Grade.** Ruled out as framed. The firmest finding here.

### 3. Basic integration free, deeper integration paid

| Candidate | What exists | Where it lands |
|---|---|---|
| Combined analytics across repositories | per-branch files; nothing combines them (PTL F5) | PTL's team layer: **option 1** |
| TraceScene over runs | a name; GraphScene emits no events (F02 §4) | local TraceScene free (PTL); a cross-repository view is **option 1** |
| RagScene tuned to DevScene's corpus | no code; it would be index configuration (Inference, F02 §4) | sellable only as shipped presets or evals, protected like option 1 by being first and better (Inference) |

- **The variant that survives.** Paid connectors from DevScene to third-party commercial systems a team already pays for (an issue tracker, an observability vendor, an identity provider): the Grafana and Kong pattern (Inference, F03 §1.2, §5.1). Nothing in the repository builds one, and no fork checked which systems adopters use (F03 open question 3).
- **Grade.** As #497 frames it, option 3 is option 1 relabelled, with a thin preset line added. The connector variant is open and unevidenced.

### 4. Private delivery, source to payers (option B)

- **Grounds.** New code only (fact 3). Costs: two release trains, access administration, trials, never public PyPI, a self-built offline key (F04 §2.2, §3.2). "Pay to see" stops casual free-riding better than A; a licensee can still leak (F04 §3.3). Private code leaves public view, and employers read code (Documented, F03 §3.3, small 2013 sample), a direct cost to public visibility (Inference).
- **Grade.** Open as a fallback for option 1 or 3: PTL's "Move to B only if real leakage appears" still holds (F04 §3.3).

### 5. Solo on the orchestrated path, teams on the script drivers

The reading that fits the repository: **free** = the orchestrator session calling `flow-walker.sh` over GraphScene, which is what the watcher runs by default today (fact 2); **paid** = the script-driven drivers, of which only planning's exists and is opt-in.

- **For.** No second path is added: #425 already keeps both, split by start mode (#425 → **Script-driven autonomous flow**). GraphScene stays in public use through the free path (F02 §3). A solo developer keeps every flow, headless runs included, through the orchestrator session.
- **Against (Inference unless cited).**
  - In #425's plan the driver becomes the headless default; under option 5 solo watcher and remote users would never get it, and the free path's orchestrator sessions would stay the default for them.
  - Only future drivers can be closed: the planning driver is already Apache on `dev` (fact 3), and a fork can write further drivers against the Apache host, as #425 describes them ("reusing the shared pieces").
  - A paid driver launches the `claude` binary per node, the case F04 §4.6 reads as plausibly "running Claude Code in your products", with its open question on the Commercial Terms.
  - No fork shows a team would pay for an execution mode rather than for something only a group needs.
- **Grade.** Open, weak. Not ruled out: it breaks no settled constraint, and #425's decision is what #497 asks it to be weighed against.

### 6. Sub-package wiring team-only

- **Grounds.** 0.7.x ships branch statistics, run analytics and docs retrieval under Apache-2.0, wired in: `search_docs` in 11 agents' `tools:`, `record_run_analytics` after every watcher session, `statistics-plan-writer` at Phase D (Documented, F02 §4). Those versions stay free with their wiring (fact 3), so only future versions could gate it, the same mechanism as outcome 10. Retrieval's TypeScript backend sits inside DevScene's npm package, the one hard coupling of fourteen (Documented, F02 §4), and must be cut out first. Removing wiring present in 0.7.x reads as taking features back, and a fork restores it from 0.7.1 (Inference). Grafana's own-stack links are free (F03 §1.2).
- **Grade.** Open for future versions only, weak, on the same standard as outcome 10.

### 7. Other parts as packages, and future features

- **Grounds.** The guard hooks and the prompt-injection prescan are the most separable pieces; the rest are tied to `harness-run-lib.sh` (7,996 lines, 196 `hr_*` functions) (F02 §5). All are in 0.7.1, so already Apache; PTL dropped paid sandboxing. Each package needs licence metadata, a release and a lifted slice of the shared library (F04 §1, F02 §5). Small packages for Claude Code users widen the public, usable surface (Inference; no demand searched).
- **Grade.** Open as free packages; nothing to sell. Future features are §4.

### 8. A customer-run PostgreSQL

- **Hosting.** A customer-run database keeps clear of holding customer data and of breaches; a maintainer-run one does not. Corruption from a bug becomes ordinary software liability, which changes once code is paid (PLD Unverified; Lawyer; F04 §5.1).
- **GraphScene store.** DevScene does not need it: its ledger and round files are the record, and a checkpointer would be a second source of truth (`docs/second-runtime-port-decision.md` → `## 3.`; F01 §6). The need is a GraphScene adopter's. The load is real but bounded: advisory locks behind poolers, admin-step migrations, CI across PG 15–19, two adapters kept equal (F04 §5.2). F01 puts SQLite first, Postgres later.
- **RagScene index.** Already released free: `docs-retrieval-service` "keeps its index in a Postgres reached by connection string … a Postgres the operator runs" (Documented, `docs-retrieval-service/README.md:5`, `:7`), and it ships in 0.7.1 (`git ls-tree devscene--v0.7.1`). That is the customer-run answer already working, and under fact 3 it is not sellable.
- **Grade.** Ruled out as paid, as PTL already did. The GraphScene store is open as a free extra after SQLite.

### 9. No workable monetisation

- **For.** No measured paying share (F03 §4.3). The one licence-required case with a known outcome failed: PySimpleGUI, "large companies with hundreds of users and only a handful of paid licenses" (Documented, F03 §4.2). Sidekiq's optional $50 licence, an alternative to the LGPL rather than a required team licence, sold 33 in nine months (F03 §4.1).
- **Against.** Sidekiq is "the main documented success": Pro at $500 sold about 140 copies, about $70,000, in a year (2012–13), revenue rose "about +75% in 2016", and there are "several thousand customers" now (Documented, F03 §4.1). Three .NET relicensings are installed in volume with outcome unknown (F03 §2.2).
- **Every monetised route has a cost here.** Under the CRA, paid support and above-cost donations may count as commercial activity; only below-cost donations are clearly outside (Unverified, sources disagree; Lawyer, F04 §5.1).
- **Grade.** Cannot decide. Licence revenue for a solo, self-run developer tool is proven once, for features that save money at scale (Sidekiq). It is unproven for licence-required permission and for governance features, and for an AI-agent harness with no audience yet.

### 10. Everything open, teams bound to pay by licence

**How it could work at all, concretely:**

1. Future releases of the core move from Apache-2.0 to a form that charges company use: an EE or commercial licence, BSL 1.1 with an Additional Use Grant for individuals, PolyForm Noncommercial, or PolyForm Small Business above its threshold (Documented, F04 §2.1). FSL, PolyForm Internal Use, SSPL and Sustainable Use cannot charge internal team use; ELv2 and the Fair Core License charge only key-gated features, which is the EE-folder case (F04 §2.1). None of the charging forms is OSI open source, so the honest label is "source-available". AGPL with a commercial exception would be OSI-approved, but it charges nothing for internal use (Inference; AGPL in use: Mattermost, Redis, Elastic, F03 §1.2, §2.1).
2. The maintainer, as sole copyright holder, may relicense future versions at any time (PTL `:272`, **No expiry.**); 300 of 300 commits are the maintainer's (Documented, F04 §1).
3. **What a forker can still do.** Fork `dev` at the last Apache commit, rename it, and give it to any company free for ever. That copy is lawful. It lacks only later versions and the name (fact 3).
4. **What a forker of a new version does.** Breaches the licence. Levers: a DMCA notice per fork, undone by counter-notice unless suit follows within 10–14 days; a trademark claim if "DevScene" is registered; a copyright suit, without US statutory damages unless registered within three months of publication (Documented, F04 §2.2), and with thin damages (Inference, F04 §2.2).
5. **Who pays, then.** Companies whose procurement or licence scanners make them pay once asked (PTL → `### F4`, Inference there, not re-checked; F04 §2.2). A company running the last Apache release, or a renamed copy, internally is invisible.

- **Solo and showcase.** BSL with an individual grant or PolyForm Small Business keeps the solo developer free; Noncommercial charges them at work (F04 §2.1). Code stays readable (F03 §5.5); GraphScene loses what little library adoption it might have (Inference, F01 §7). Studio's SignPath eligibility becomes PTL open question 2 for the whole core (F04 §4.4).
- **Evidence.** One known failure (PySimpleGUI: "even clear licensing terms didn't consistently change that behavior") and three unknowns (F03 §2.2, §4.2). Two of three large relicensings went back to an OSI option, Redis after about 14 months and Elastic after about 3.5 years (dates Documented; the reading Inference, F03 §2.1).
- **Grade.** Open, weak: it works only as "companies that would pay once asked do pay", and it costs the open-source label most.

### 11. Everything free, Sponsors and donations

- **Yield.** A cumulative mean of about $1,430 per Sponsors recipient since 2019, skewed, so the median is lower (Inference on Documented figures, F03 §3.1); organisations gave nearly 40% in 2022. PySimpleGUI about $150 a month at peak; Babel about half the $333,000 a year it needed. The large "sponsorship" incomes were a product or retainers sold through the channel (F03 §3.2).
- **Stars and forks.** Three of four of 791 developers consider stars (Documented, F03 §3.3); employers rated fork counts unreliable and read the code (Documented, small 2013 sample). Named forks link back; renamed forks compete (Inference, unmeasured). Today: 2 stars, 2 forks, and a `FUNDING.yml`.
- **Grade.** Open. On the evidence it funds pocket money, not a salary, unless it carries a product or a contract. It keeps the most visible and usable for free, joint with outcome 9 (Inference).

---

## 4. How each line applies to features not yet built

Under outcome 10 every row is licensed; it is left out.

| Future feature | Source | Option 1 (PTL's rule) | Option 2 / 5 (engine or drivers paid) | Option 3 / 6 (integrations paid) |
|---|---|---|---|---|
| Unit-loop, review, QA, Run-gates drivers | #425 | free | **paid**: the free engine shrinks with every flow moved | free |
| Run summary per branch | #494 | free | paid under 2 (a node and a record in the host, F02 §4) | arguably paid |
| SQLite store, event callback, Mermaid renderer | F01 §5 | free | free | free |
| Local TraceScene | PTL | free | free | paid |
| Cross-repository analytics, approvals, org policy, per-member budgets | PTL, roadmap #21 | **paid** | — | paid (analytics) |
| A budget cap for one person | roadmap #21 | free (one person needs it; Inference) | — | — |
| Third-party connectors | F03 §5.1 | outside the rule | — | candidate |

**Inference.** PTL's rule, "paid is what only a group needs", touches none of #425's future drivers, and a rule of "code that reads many branches or repositories" (F02 §5) gives the same answer. A rule that puts the flow host, or its future drivers, on the paid side moves DevScene's future run engine there one flow at a time. A rule of "integrations are paid" reaches only future versions of released wiring, or code that reads open formats a fork can reimplement.

---

## 5. The earlier documents, re-checked

**`docs/paid-team-layer-research.md`.** Rows that hold with no new reason are omitted; F5's "281 commits" is now 300 of 300 (F04 §1).

| Point | Status after forks 01–04 |
|---|---|
| Decision 1, no hosting | **Holds.** A customer-run Postgres stays clear; a maintainer-run index or database would not (F04 §4.5). RagScene's predecessor already runs that way (§3.8). |
| Offline key, no phone-home | **Holds**, but Polar's keys validate online, which breaks the no-phone-home rule; the offline key must be self-built (F04 §3.2, §4.5). |
| "Free is everything one person needs" | **Holds**; §4 shows it leaves the future engine free. |
| `### Enforcement without hosting` item 1 (a licence "modelled on the Sustainable Use License or FSL" requiring a key for team use) and `### What a team pays for` (relicensing "under PolyForm Small Business or FSL") | **Do not hold for FSL or Sustainable Use.** Neither charges internal team use; an EE or commercial form does, and PolyForm Small Business only above its threshold (F04 §2.1). The decided EE licence is unaffected. |
| **Rejected: PolyForm**, no reason given | **Now has one:** Small Business leaves most likely adopters free; Noncommercial charges the solo developer (F04 §2.1). |
| One-way dependency | **Holds**, with a mechanism: entry points plus an import-linter contract (F04 §4.2). |
| F2, Anthropic's terms | **Holds, sharpened.** The billing conflict is settled (the change was paused); new: "ordinary, individual usage" for plan limits, and whether the maintainer must accept the Commercial Terms to sell a package that launches `claude` (F04 §4.6). |
| Not in PTL | **New:** CRA and PLD status may reach paid support and above-cost sponsorship, not only paid code (Unverified, Lawyer, F04 §5.1). **New:** third-party connectors as a possible paid line (F03 §5.1). |

**`docs/second-runtime-port-decision.md`.**
- **§3, a checkpointer as a second source of truth: holds for DevScene** (F01 §6), so a GraphScene store serves adopters, not DevScene teams (§3.8).
- **§4, billing on the API: holds** as the reason agents are CLI sessions (F01 §6); every option keeps it.
- **§5, the orchestrator's judgment: partly superseded** by #424 / #495 and #425's headless default (F01 §6). It still supports keeping an orchestrator session, which is what option 5's free path is.

---

## Open questions

1. **Demand.** No fork measured whether any team would pay for governance, connectors, scale features or support. Only a real offer gives a number; services are the cheapest probe (F03 open question 1).
2. **Third-party connectors.** Which commercial systems DevScene adopters use would decide whether option 3's surviving variant has anything to sell.
3. **Lawyer:** CRA and PLD status of services, above-cost sponsorship and a paid module; the EE licence text; whether the maintainer must accept Anthropic's Commercial Terms to sell a package that launches `claude` (F04 open questions 1, 3, 4).
4. **SignPath:** whether Studio stays eligible when its screens call a source-available CLI module, or a wholly source-available core under outcome 10.
5. **Trademark.** Registering "DevScene" is the only lever that also binds Apache forks, under every paid option and as name protection under outcome 11 (F04 open question 6).
6. **Showcase weighting.** Only the maintainer can say how much showcase loss (options 4, 10, and option 1's source-available folder) is worth an unmeasured revenue gain.

## Fork verdict

The evidence rules out two options: closing the integration layer (option 2), because the flow host holds no integration and is the free product's engine; and a paid Postgres store (option 8), because DevScene's state needs none and RagScene's customer-run Postgres index already ships free in 0.7.1. Option 3 as framed collapses into the governance layer of 2026-11-24, leaving third-party connectors as an unevidenced variant. Everything else is open: services and the governance EE layer without demand evidence; private delivery as a fallback; and, as weak, solo-orchestrator / paid-drivers (option 5), gated wiring in future versions (option 6) and licence-required payment (outcome 10), each because it charges only future versions that a fork can match from the Apache code. All-free with sponsorship serves the showcase best and, on the evidence, yields pocket money. Licence revenue for a solo, self-run tool is proven once, for scale features (Sidekiq), and unproven for permission or governance; so the evidence does not favour a paid line over services plus sponsorship, nor rule one out, and whether any monetisation is workable cannot be decided without a real offer to real teams. Nothing here contradicts PTL's order of services first, sponsorship alongside, team code public and EE-licensed, integrations and future drivers free. Confidence: high on the two exclusions, which rest on repository facts and licence texts; low on everything that turns on demand.

## Review response

Review: `reviews/05-free-paid-lines.md`. I checked each claim before applying it: #425's two paths by start mode (`gh issue view 425`); `scriptDrivenPlanning` `"default": false` (`schemas/devscene.config.schema.json:373-376`); `docs-retrieval-service/README.md:5`, `:7` and its presence in `devscene--v0.7.1`; Sidekiq in F03 §4.1; F04 §2.1's ELv2 / FCL / Internal Use sorting; the labels in F03 §2.1 and F04 §2.2; PTL `:225` and `:272`.

- **Must 1, option 5:** applied; re-read as free orchestrator path plus walker, paid future drivers; graded Open, weak; fact 2 states the opt-in default and #425's start-mode split.
- **Must 2, option 6 against outcome 10:** applied; both Open, weak, on one standard stated in the method.
- **Must 3, services unassessed:** applied; row C and §3 entry; the verdict no longer endorses an unassessed route.
- **Must 4, "licence revenue unproven":** applied in §3.9 and the verdict, in the reviewer's wording.
- **Should 1–7:** all applied (RagScene half of option 8; "adapter trivially rewritten"; ELv2 / FCL caveat and Internal Use; the four labels, relicensing cited to PTL `:272`; Polar under no phone-home; RagScene presets; scale and reliability line in §3.1).
- **Should 8, length:** applied (§3 cut to grounds and grade, §1 cited not restated, Holds-only PTL rows dropped, §4 slimmed, verdict lists each option once). About 4,500 words without this section (4,740 with it), tables and paths included: still over 4,000, because the added services row and option 5 test cost what the cuts saved.
- **Nice 1–4:** applied (PTL `### What a team pays for` FSL lead; AGPL line; "joint best with outcome 9", labelled; option 1's source-available folder). **Nice 5:** no change needed.
