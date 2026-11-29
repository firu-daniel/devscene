# Scene integration layer research — synthesis

**Who reads this:** the maintainer deciding what GraphScene must gain before extraction and adopter integration (#425), and where, or whether, a free / paid line sits across the Scene suite (#497). **It owns:** the merged answer of five forks over two rounds; where forks disagree or a revision moved a verdict, and how that is resolved; the cross-fork risks; ordered next steps; one de-duplicated list of open questions. **It does not own:** the evidence. Findings are cited to the fork section holding them; nothing was re-researched, and every number is a fork's.

## How this was researched

**Date and route.** Both rounds ran on **2026-11-29**, on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. A shared brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)) set the work. Round 1 ran forks 01–04 in parallel; round 2 ran fork 05 over the reviewed round 1 files. Every fork's first review was **FAIL**. Each fork was revised and answers its review in its `## Review response`; none had a second review.

| Fork | Round | Review verdict | Final state |
|---|---|---|---|
| [`01-graphscene-comparison.md`](01-graphscene-comparison.md) | 1 | **FAIL** (1 MF, 10 SF, 4 NtH) | All applied but LlamaIndex nesting (Unverified) |
| [`02-flow-host-module-map.md`](02-flow-host-module-map.md) | 1 | **FAIL** (3 MF, 7 SF, 6 NtH) | Applied, some in part (0.7.1 walker claim partly; length) |
| [`03-open-core-precedents.md`](03-open-core-precedents.md) | 1 | **FAIL** (3 MF, 9 SF, 4 NtH) | Applied, some in part (length); one NtH not applied; Prefect Unverified |
| [`04-licensing-delivery-constraints.md`](04-licensing-delivery-constraints.md) | 1 | **FAIL** (3 MF, 7 SF, 4 NtH) | All applied but the EUIPO fee (Unverified) |
| [`05-free-paid-lines.md`](05-free-paid-lines.md) | 2 | **FAIL** (4 MF, 8 SF, 5 NtH) | All applied; still about 4,500 words |

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a fork cites a source; its label carries over), **Inference** (this synthesis's own unless attributed), **Unverified** (as a fork marked it). Fork 04's **Lawyer** points need a lawyer before any licence text, contract or price; this is not legal advice.

**Settled framing** (`_brief.md` → `## Framing given by the maintainer, to be taken as settled`): any outcome is acceptable, none of the paid ones included; no hosted products; Studio stays fully open source; Anthropic's terms bound paid features touching how Claude is called; the suite is also a public showcase of the maintainer's work, who is job-searching, and revenue is secondary to that; released or public Apache-2.0 code stays free.

`05 → §3` means fork 05, section 3. **PTL** is `docs/paid-team-layer-research.md`.

---

## 1. The answer in brief

- **GraphScene is a sound control-flow walker for agent pipelines, not a general flow-graph library.** It has no data state, dynamic fan-out, composition, history or Windows support (`01` verdict).
- **Its standalone audience is probably small to none** (Inference, `01 → §7`); Microsoft Agent Framework's YAML workflows are the closest competitor.
- **Five gaps should close before extraction** (`01 → §5`). **The flow host is almost all DevScene's own:** about 300 lines (5%) move to GraphScene (Inference, `02 → §2`).
- **The closed integration layer, with the flow host as the bridge, is ruled out as framed.** The host holds no integration code and is the free product's run engine (`02 → §3`, `§4`; `05 → §3.2`).
- **Nothing else is decided** (`05` verdict). Services and the 2026-11-24 governance layer are open without demand evidence; private delivery is a later fallback; paid future drivers, gated wiring and licence-required payment are open but weak. All-free with sponsorship serves the showcase joint best with no monetisation (Inference); on aggregate evidence, sponsorship alone yields pocket money. Whether monetisation works needs a real offer to real teams. The evidence contradicts neither PTL's order nor outcome 9 or 11 (Inference).

---

## 2. Question 1: GraphScene as a generic library

GraphScene is 4,881 source and 9,142 test lines, 0.1.0, unpublished, with one caller and one graph. A walk's state is "a position, never a history" (Documented, `01 → §1`).

**Where it stands** (`01 → §3`, `§4`):
- **Ahead:** a schema-validated graph file with five static checks; review rounds as a primitive; the `undelivered` class, its breaker and per-set STOP / PAUSE / cap (Inference from pages read); a CLI step mode.
- **Behind:** no data state, fixed fan-out, no subgraphs; one `fcntl`-locked JSON file, latest state only; no event stream beyond hooks; no renderer; nodes are an `Executor`, not functions.
- **Shared, so not an edge:** a graph as a file (Microsoft Agent Framework); per-node retry (LangGraph); provider neutrality and CLI-session nodes (Inference).

**The gaps, sorted** (weight is what a non-DevScene adopter would miss; Inference, no survey; `01 → §5`):

| Sort | Gap |
|---|---|
| **Adopt**, before extraction | SQLite store with history (LangGraph, Burr, CrewAI ship one; fixes Windows); event callback over every passage (tracing, live output); Windows lock; Mermaid diagram (#425 "Rendering", Studio); function-node convenience executor (first-hour friction) |
| **Build later** | Replay / fork; subgraphs; dynamic fan-out; Postgres store, when #425's flows demand them |
| **Out of scope** | Typed data state with reducers (a different library); debugger UI (Studio's or TraceScene's); token streaming (inside the executor) |

**Audience.** No evidence of demand was found (`01 → §7`). As engineering it reads well, at about 1.9 test lines per source line (Inference, `01 → §7`). The flow host is its only public adopter (Inference, `02` verdict).

**Answer.** Enough for DevScene, not for a general library, even after the adopt rows land, which pay off for DevScene either way (Inference, `01 → §7`). Confidence: high on capabilities, low on audience.

---

## 3. What stays in `devscene-flow-host`, and what moves (#425)

The rule: "anything useful without DevScene goes in GraphScene"; other integrations get their own `devscene`-prefixed package (Documented, `02 → §1`).

| Moves to GraphScene | Fixed in GraphScene instead | Stays in the flow host |
|---|---|---|
| `host/session_process.py` (generic; POSIX only) | An executor record on `Launch` / `NodeResult`, removing `node_sessions.py`'s pairing | All of `records/` and `commands/`; round and reviewer-file rules; resume; planning entry, hooks, run exits |
| `FileRunSignals`, `FileDispatchCounter`, with file names as parameters | A public round-of-node lookup | `ClaudeExecutor`, `session_stream.py` (DevScene's by decision) |
| `refusals.py`'s lock, a near copy of `FileStateStore.lock` | | `node_sessions.py`'s log layout; `run_control.py`'s names and limits |
| `session_env`; the sink protocol shapes (Inference); the small prompt-variant checks | | `revision_findings.py` (refuted as a candidate) |

Source: `02 → §2`. #497's candidate list holds except the usage pairing and `revision_findings.py`.

**Must #425 wait for the free / paid decision?** Extraction and adopter integration need not: the moving code is already Apache-2.0 (`04 → §1`), and every rule in `05 → §4` keeps GraphScene's adopt rows free (Inference). Only option 5 reaches a later milestone: it would make the future unit-loop, review, QA and Run-gates drivers paid (`05 → §4`). #425's decided headless default stands unless option 5 is kept; rule on it before #425 plans its next driver (Inference).

---

## 4. Question 2: where the free / paid line sits

### 4.1 Four facts every option meets

1. **Nothing in the flow host is an integration.** Every link between the packages is an open wire outside it: one MCP tool, one JSONL manifest, files under `<stateDir>` (Documented, `02 → §4`).
2. **The flow host is the free run engine.** Every semi-autonomous and autonomous planning run uses it, with no bash fallback on `dev` (Documented, `02 → §3`).
3. **Public code stays free under any name but "DevScene".** The Apache-2.0 grant is irrevocable and covers `dev`, not only 0.7.x; it grants no trademark (Documented, `04 → §1`).
4. **Enforcement against a renamed free copy is weak for a solo maintainer.** The buyer's compliance, the trademark and the next version enforce (Inference, `04 → §2.2`). The one documented redistributor case, Neo4j, ran from 2018 to at least 2024 and recovered $597,000 plus interest (Documented, `03 → §2.3`).

### 4.2 Every option, on the same criteria

Grades are fork 05's: "ruled out" breaks a constraint or cannot deliver; "weak" where costs are high and no evidence supports it.

| # | Option | A team pays for | Build / maintain | Fork / rename; constraints | Showcase | Grade |
|---|---|---|---|---|---|---|
| C | Services (PTL option C) | the maintainer's time | time per customer; no paid code | a fork may sell services, not under the name; CRA Unverified | maximal | **Open**, demand unmeasured |
| 1 | Governance-only team layer, EE folder (PTL) | policy, approvals, combined analytics, budgets, audit | seams, `team` verbs, key, EE text with a lawyer | `ee/` patchable against the licence; rival rewrite lawful | public, source-available folder | **Open** |
| 2 | Integration layer closed, flow host as bridge | links that do not exist | revert or duplicate the engine | released host cannot be closed; one-way rule breaks | removes GraphScene's only user | **Ruled out as framed** |
| 3 | Basic integration free, deeper paid | cross-repo analytics, TraceScene over runs, tuned RagScene | new code reading open formats | anyone can write the same | as 1 | **Cross-repo part collapses into 1**; single-repo part thin (§5); connectors open |
| 4 | Private delivery, source to payers (option B) | a new private package | two release trains, access admin, trials | a licensee can leak; the contract binds | private code invisible | **Open, later fallback** |
| 5 | Solo on orchestrated path, teams on script drivers | future drivers | free path kept; drivers paid | planning driver Apache; a fork can write drivers | GraphScene stays in the free path | **Open, weak** |
| 6 | Sub-package wiring team-only | wiring in future versions | cut retrieval's TS backend out of `cli/`; key check | 0.7.x keeps its wiring free | reads as features taken back | **Open, weak** |
| 7 | Other parts as packages | nothing | per-package release and licence metadata | already Apache | widens it | **Open, as free packages** |
| 8 | Customer-run Postgres, paid | a store DevScene does not need | locks, migrations, PG 15–19 CI | a fork may write its own adapter | neutral to positive | **Ruled out as paid** |
| 9 | No workable monetisation | — | none beyond the suite | none | maximal | **Cannot decide** |
| 10 | All open, licence requires team payment | permission for future versions | relicensing, key, lawyer | Apache versions forkable; new ones only by breach | visible, not OSI | **Open, weak** |
| 11 | All free, Sponsors and donations | nothing | none beyond the suite | renamed forks compete; above-cost donations Unverified under CRA | maximal | **Open**; pocket money on the evidence |

Source: `05 → §2`, cells shortened. A solo developer's free share shrinks most under option 2 (planning runs fail), option 6 (future wiring withheld) and outcome 10 under PolyForm Noncommercial (`05 → §2`). Services combine with every row but 9; sponsorship with all.

### 4.3 The closed-bridge idea

Fork 04 answers each constraint in #497 (`04 → §4`). Free flows depend on the host, so it cannot be closed; a paid part needs a complete free host plus a separate package of new code, and fork 02 shows the free host is the whole current package (`02 → §3`). The one-way rule is kept by entry points and an import-linter contract, but each seam is public Apache, so anyone may write a free rival bridge (Inference, `04 → §4.2`). Only new code can be closed (`04 → §4.3`). Studio holds if it only calls CLI verbs; ask SignPath (`04 → §4.4`). Hosting is clear on customer machines, with Polar's online key and a maintainer-run index as edges (`04 → §4.5`). A package launching `claude` must run it unmodified, and team runs on Pro or Max logins strain "ordinary, individual usage" (Documented clauses, Inference application, `04 → §4.6`).

A split leaves to sell only new code reading open wires across repositories (already PTL's team layer), new event wiring, or RagScene configuration, all of which a fork can write too (Inference, `02 → §4`; `05 → §3.3`). Grafana sells self-run plugins reaching third-party systems and ships links to its own open backends free; no vendor was found closing links inside its own stack (Documented, `03 → §1.2`). **Answer:** ruled out as framed. Paid connectors to third-party systems a team already pays for survive as open and unevidenced (`03 → §5.1`).

### 4.4 The open routes, each with For and Against

**Services (C): open, demand unmeasured.** For: no paid code to enforce; requests show which team features matter (PTL); Valsorda's six yearly retainers "in the five-figures range" are the contract-based income on record (Documented, `03 → §3.2`). Against: the large earners had an audience first (Inference, `03 → §3.2`), and this repository has 2 stars; no demand was measured; paid support may be commercial supply under the CRA (Unverified, Lawyer, `04 → §5.1`). It is the cheapest probe of demand, not evidence of it (`05 → §3`).

**Governance-only team layer (1): open.** For: self-run precedents mostly sell governance (SCIM, audit, retention, SSO) (Documented, `03 → §1.2`); it meets every constraint (`04 → §4.2`). Against: none of it exists (PTL → `### F5`); a renamed fork may lawfully rewrite it against the Apache seams and committed `run_analytics/` files, so it is protected only by being first and better, the same objection outcome 10 meets (Inference, `05 → §3.1`); the EE folder is source-available; no fork supplies demand, and PTL's free-core warning stands; team-scale runs on members' Pro or Max logins strain "ordinary, individual usage" (`04 → §4.6`).

**No workable monetisation (9): cannot decide.** For: no paying share was measured (`03 → §4.3`); the one licence-required case with a known outcome, PySimpleGUI, failed: "large companies with hundreds of users and only a handful of paid licenses" (Documented, `03 → §4.2`); Sidekiq's optional $50 licence, a permission-only offer, sold 33 in nine months (Documented, `03 → §4.1`). Against: Sidekiq Pro at $500 sold about 140 copies, about $70,000, in 2012–13, with "several thousand customers" now (Documented, `03 → §4.1`); three .NET relicensings are installed in volume with revenue unpublished (`03 → §2.2`). Licence revenue for a solo self-run tool is proven once, for scale features, and unproven for permission, governance or an AI-agent harness with no audience (`05 → §3.9`).

**All open, teams bound to pay by licence (10): open, weak.** How it could work (`05 → §3.10`, on `04 → §2`):
- Future releases move to an EE or commercial licence, BSL 1.1 with an individual grant, PolyForm Noncommercial, or PolyForm Small Business above its threshold; FSL, Internal Use, SSPL and Sustainable Use cannot charge internal team use (Inference on Documented licence texts, `04 → §2.1`). None is OSI, so the label is "source-available". AGPL with a commercial exception is OSI-approved but charges nothing for internal use (Inference, `05 → §3.10`).
- The maintainer holds 300 of 300 commits and may relicense future versions (Documented, `04 → §1`).
- **The fork objection:** anyone may lawfully take the last Apache commit, rename it and give it away for ever. A forker of a new version breaches the licence, but the levers are weak: a DMCA notice per fork, undone by counter-notice unless suit follows in 10–14 days; a trademark if registered; a suit with thin damages. Internal use is invisible (`04 → §2.2`).
- So it works only on companies that pay once asked. Two of three large relicensings went back to an OSI option (dates Documented, the reading Inference, `03 → §2.1`).

**All free, Sponsors and donations (11): open.** A cumulative mean of about $1,430 per Sponsors recipient since 2019, skewed (Inference on Documented figures); PySimpleGUI about $150 a month at peak; Babel about half the $333,000 a year it needed (`03 → §3.1`). Large "sponsorship" incomes were a product or retainers sold through the channel, by people with an audience first (Inference, `03 → §3.2`). Stars help a project get chosen; employers rated fork counts unreliable and read code (Documented, small samples, `03 → §3.3`). Renamed forks compete (Inference). Today: 2 stars, 2 forks, a `FUNDING.yml` (`05 → How this was researched`). It serves the showcase joint best with outcome 9 (Inference, `05 → §3.11`), and since revenue is secondary to the job search, how much pocket money weighs against an unmeasured paid gain is the maintainer's call (OQ8).

### 4.5 Features not yet built

PTL's rule, "paid is what only a group needs", leaves #425's drivers, #494's run summary, GraphScene's adopt rows and a local TraceScene free, and charges cross-repository analytics, approvals, org policy and per-member budgets (`05 → §4`). A rule putting the flow host or its drivers on the paid side moves the run engine there one flow at a time; "integrations are paid" reaches only future versions of released wiring (Inference, `05 → §4`).

**Answer.** Two options are ruled out: the closed integration layer and a paid Postgres store. The evidence neither favours a paid line over services plus sponsorship nor rules one out. Nothing contradicts PTL's order (services first, sponsorship alongside, team code EE-licensed, integrations and drivers free) (`05` verdict), and nothing contradicts outcome 9 or 11 either (Inference). With revenue secondary to the showcase, the weighting is the maintainer's. Confidence: high on the exclusions, low on anything that turns on demand.

---

## 5. Disagreements and moved verdicts

| Point | What moved or conflicted | Resolution |
|---|---|---|
| GraphScene's edge | 01's draft: no library ships a declarative graph; Microsoft Agent Framework does | The edge is a *checked* file with review rounds (`01 → Review response`) |
| Paid-integration precedent | 03's draft: none; review found Grafana, Kong | Exists, but sells third-party links: against closing own-stack links (`03 → §1.2`) |
| Licence-required payment | 03's draft: "one solo precedent, failed" | "One known failure, three unknowns" (`03 → §2.2`) |
| Solo licence revenue | 05's draft: "unproven". Review: contradicts Sidekiq | "Proven once, for scale features" (`05 → §3.9`) |
| Options 5 and 6 | 05's draft ruled both out (four ruled out) | Both Open, weak, on one stated standard; two ruled out (`05 → Review response`) |
| Services | 05's draft endorsed "services first" unassessed; 03 leans to it | Open, demand unmeasured: a probe, not evidence (`05 → §3`). 03's lean stays its own, at low to moderate confidence |
| Free host plus paid bridge | 04 offers the split as the workable bridge; 02 says the host has nothing to link | Not a conflict: 04 awaited 02's map (`04` OQ9). The split is option 3: its cross-repository part collapses into option 1; its single-repository event wiring and run summary (`02 → §4` (b)) would be a thin, distinct paid line charging what one person needs (Inference, `05 → §4`) |
| PTL's licence lead | PTL: a key licence "modelled on the Sustainable Use License or FSL" | Neither charges internal team use; an EE or commercial form does (`04 → §2.1`) |

---

## 6. What this changes in earlier documents

**`docs/paid-team-layer-research.md`** (`05 → §5`):
- **Holds:** no hosting; "free is everything one person needs"; **One-way dependency.**, now with a mechanism (`04 → §4.2`); the offline key, which Polar's online keys cannot supply (`04 → §3.2`); F2, sharpened by "ordinary, individual usage" and the Commercial Terms question (`04 → §4.6`).
- **Does not hold:** the FSL and Sustainable Use leads in `### Enforcement without hosting` item 1 and `### What a team pays for` (`04 → §2.1`).
- **Gains a reason:** **Rejected: PolyForm.** (`04 → §2.1`). **Update:** 281 commits are now 300 of 300.
- **Add:** the closed bridge, ruled out; third-party connectors (`03 → §5.1`); CRA and PLD reach (Unverified, `04 → §5.1`); no paid package on public PyPI (`04 → §2.2`).

**`docs/second-runtime-port-decision.md`** (`01 → §6`; `05 → §5`): `## 1.` holds. `## 3.`, a checkpointer as second source of truth, holds for DevScene, not for adopters, hence SQLite first. `## 4.` holds as the reason agents are CLI sessions, not as a reason for GraphScene over LangGraph (Inference). `## 5.` is partly superseded by #424 / #495 and #425's headless default. **Missing:** why GraphScene rather than LangGraph; record it before extraction (Inference, `01 → §6`).

---

## 7. Risks

Beyond the per-option risks in §4:
- **Demand is unmeasured** for every paid route and services; PTL's free-core warning and #497's thin-free-tier risk both stand untested (`03` OQ1).
- **Legal (Lawyer):** CRA and PLD status of every route that charges, services and above-cost sponsorship included; Anthropic's Commercial Terms; governing law (`04 → §3.1`, `§4.6`, `§5.1`).
- **No registered trademark**, the only lever that also binds Apache forks (`04 → §2.2`).
- **Packaging:** no `pyproject.toml` has a `license` field and no package carries its own `LICENSE` (Documented, `04 → §1`).
- **Platform:** the generic modules are POSIX only while Windows is asked for (`02` OQ2).

---

## 8. What to do first

Steps 1–4 hold under every option; step 5 informs step 6, on which 7–8 depend (Inference).

| # | Step | Source | Exit criterion |
|---|---|---|---|
| 1 | **Answer #425:** move §3's generic code into GraphScene; add the executor record | `02 → §2` | A spike moves `session_process.py` and the file mechanisms; the flow host's suite passes (`02` OQ5) |
| 2 | **GraphScene's adopt rows** | `01 → §5` | Landed before extraction, POSIX question settled first |
| 3 | **Licence metadata** for `graphscene/`, `devscene-flow-host/`, `docs-retrieval-service/` | `04 → §1` | Present before any package is published |
| 4 | **Correct PTL and the port decision** (§6); write "why GraphScene, not LangGraph" | `05 → §5`; `01 → §6` | Both edited; the record exists |
| 5 | **Optional demand probe:** a real offer to teams, services the cheapest. It bears on outcome 9 against every paid row; skipping it is also a choice | `03` OQ1; `05` OQ1 | Responses recorded, or the probe declined |
| 6 | **Maintainer decision:** choose among no monetisation (9), licence-required payment (10), all free with sponsorship (11), services (C), the governance layer (1), or a combination; and rule on option 5 against #425's headless default, which need not wait for step 5 but precedes #425's next driver | §4; `05 → §4` | A recorded ruling |
| 7 | **The trademark question**, which bears on every outcome, 11 included as name protection | `04` OQ6; `05` OQ5 | Register or not, decided |
| 8 | **If step 6 charges any money** (services and above-cost sponsorship included): the Lawyer questions; SignPath for a paid module | `04` OQ1–5 | Answered before any licence, contract or price |

---

## 9. Open questions

Source (fork, open-question number), then who settles it.

**GraphScene**
1. Microsoft Agent Framework's static checks and parallel `Foreach`; LangGraph Studio without a key; LlamaIndex nesting. 01 OQ1–3. Hands-on.
2. Does any team outside DevScene run CLI-session agents under a checked graph? 01 OQ4. A quickstart at extraction.
3. Executor record on `Launch` / `NodeResult`; a public side store; `NodeSessions` fan-out; a POSIX-only runner. 02 OQ1–4. Maintainer, in #425.
4. How large is the generic part really? 02 OQ5. §8 step 1.
5. A Postgres `StateStore` across dropped connections and PgBouncer. 04 OQ8. Hands-on, later.

**Free / paid line**

6. Would teams pay for governance, connectors, scale or support, and which systems do they use? 03 OQ1, OQ3; 05 OQ1–2. §8 step 5.
7. The .NET relicensings' revenue; Prefect's self-hosted tier. 03 OQ2, OQ5. Watch, or ask.
8. How much showcase loss is worth an unmeasured gain, with revenue secondary to the job search? 05 OQ6. Maintainer.
9. Register "DevScene" and "GraphScene"; US copyright within three months of a paid release. 03 OQ4; 04 OQ6–7; 05 OQ5. Maintainer.

**Legal and terms**

10. EE or commercial licence text; key-check removal as circumvention. 04 OQ1–2. Lawyer.
11. CRA and PLD status of services, above-cost sponsorship and a paid module. 04 OQ3; 05 OQ3. Lawyer.
12. Anthropic's Commercial Terms for a sold package launching `claude`; team runs on Pro or Max logins. 04 OQ4; PTL `## Open questions` item 1. Lawyer or Anthropic.
13. Studio's SignPath eligibility beside a source-available module or core. 04 OQ5; 05 OQ4. SignPath.

---

## Fork files and reviews

| Fork | File | Review |
|---|---|---|
| Brief | [`_brief.md`](_brief.md) | [`_review_brief.md`](_review_brief.md) |
| 01 — GraphScene comparison | [`01-graphscene-comparison.md`](01-graphscene-comparison.md) | [`reviews/01-graphscene-comparison.md`](reviews/01-graphscene-comparison.md) — FAIL |
| 02 — the flow host's module map | [`02-flow-host-module-map.md`](02-flow-host-module-map.md) | [`reviews/02-flow-host-module-map.md`](reviews/02-flow-host-module-map.md) — FAIL |
| 03 — open-core precedents | [`03-open-core-precedents.md`](03-open-core-precedents.md) | [`reviews/03-open-core-precedents.md`](reviews/03-open-core-precedents.md) — FAIL |
| 04 — licensing and delivery | [`04-licensing-delivery-constraints.md`](04-licensing-delivery-constraints.md) | [`reviews/04-licensing-delivery-constraints.md`](reviews/04-licensing-delivery-constraints.md) — FAIL |
| 05 — free / paid lines | [`05-free-paid-lines.md`](05-free-paid-lines.md) | [`reviews/05-free-paid-lines.md`](reviews/05-free-paid-lines.md) — FAIL |

## Review response

Review: `reviews/README.md`. Each claim was checked against the forks first.

- **MF1, costs:** applied; §4.2 has build / maintain and fork / constraints columns from `05 → §2`.
- **MF2, C and 1:** applied; §4.4 gives both For / Against from `05 → §3`.
- **MF3, next steps:** applied; §8 step 5 is an optional probe, step 6 the decision (incl. option 5), step 8 conditional.
- **SF1–3:** applied (full showcase framing; 9 / 11 uncontradicted, labelled Inference; sponsorship qualifiers).
- **SF4:** applied; #425's default stands unless option 5 is kept, labelled Inference.
- **SF5:** applied in §4.2 row 3 and §5.
- **SF6, SF7:** applied (method table; labels carried over).
- **NtH1–5:** applied (prompt-variant checks, Neo4j, $50 licence, AGPL, "neutral to positive"). **NtH6:** no change; §1 serves as the verdict.
- **Length:** cuts to §2, §6, §7 and §9 keep it near 4,300 words.
