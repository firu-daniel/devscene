# Studio manager edition research — synthesis

**Who reads this:** the maintainer, deciding whether to sell DevScene Studio, or a manager edition of it, to leads and managers as an overview of their teams' DevScene work, while DevScene itself stays free. **It owns:** the merged answer of four forks; where they pull against each other and how that is resolved; an ordered first plan with a stop rule; one de-duplicated list of open questions. **It does not own:** the evidence. Every finding is cited to the fork section that holds it, and its sources are cited there. Nothing was re-researched.

## How this was researched

Supervised session, **2026-12-03**, branch `chore_studio_manager_edition_research`, cut from `dev`. A shared brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)) set the work. Four forks ran in parallel; each had one review and one revision, answered in its `## Review response`.

| Fork | Review (MF / SF / NtH) | Final state |
|---|---|---|
| [`01-engineering-intelligence-market.md`](01-engineering-intelligence-market.md) | [PASS](reviews/01-engineering-intelligence-market.md) (0 / 6 / 4) | All applied; NtH3 in part (a 403) |
| [`02-monitoring-law-and-design.md`](02-monitoring-law-and-design.md) | [PASS](reviews/02-monitoring-law-and-design.md) (0 / 7 / 7) | All applied; verdict firmer on Austria |
| [`03-existing-manager-views.md`](03-existing-manager-views.md) | [FAIL](reviews/03-existing-manager-views.md) (1 / 5 / 3) | Applied, two in part; verdict narrowed |
| [`04-studio-form-and-licence.md`](04-studio-form-and-licence.md) | [FAIL](reviews/04-studio-form-and-licence.md) (3 / 5 / 6) | All applied; option C raised to a close second |
| [`05-linear-product-and-pricing.md`](05-linear-product-and-pricing.md) | [PASS](reviews/05-linear-product-and-pricing.md) (0 / 3 / 7) | Added 2026-12-03 under [`_linear_brief.md`](_linear_brief.md); all applied |
| [`06-stacking-on-linear.md`](06-stacking-on-linear.md) | [FAIL](reviews/06-stacking-on-linear.md) (1 / 8 / 8) | Added 2026-12-03; all applied; verdict moved in part (option F reweighed) |
| [`07-linear-business-agents-and-people.md`](07-linear-business-agents-and-people.md) | [FAIL](reviews/07-linear-business-agents-and-people.md) (2 / 5 / 3) | Added 2026-12-03; all applied; Studio verdict now "stands", policy lock per rule 4 |

Forks 05–07 were added the same day, on branch `chore_studio_manager_linear_research`, to ask how the edition stacks on top of Linear; they are merged in `## 11.` and leave §1–§10 as written.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented**, **Inference** (this synthesis's own unless attributed), **Unverified**. **Lawyer** points need a lawyer before any licence, contract, sale or price. This is not legal advice. `03 → §4` means fork 03, section 4. **PTL** is `docs/paid-team-layer-research.md`; **SIL** is `docs/scene-integration-layer-research/README.md`. Every fork runs over 4,000 words, mostly tables and review responses.

---

## 1. The answer in brief

- **There is a paid category for this, and it is crowded.** "Engineering intelligence" tools (DX, Jellyfish, LinearB, Swarmia, Span, Haystack, Axify and others) charge **$9–$59 per tracked developer a month**, and measuring AI agents is now their lead product. Atlassian paid about $1B for DX (`01 → §2.1`, `§3`, `§4.1`, Documented).
- **The vendors already give managers usage, spend and some agent outcomes.** Claude Team/Enterprise, Claude Code Review, Copilot, Cursor, Codex and Devin show adoption, cost and activity per user, and in part agent PRs merged, time to merge, review findings by severity and cost per session (`03 → §1`, Documented). A manager edition must not resell those.
- **What only DevScene can show is narrower:** agent work tied to a plan sized before the work; the severity-weighted cost of human review on it; parks and waits; the team's own gates and the harness's pre-PR review chain; cost per planned point and phase, across repositories (`03 → §3`, `§6`; `01 → §5`).
- **The records are not ready to roll up.** They are per branch by design, carry no repository or team key, mix Markdown with four JSON schemas, report 100% for 153 of 180 unreviewed branches, and lose stalls and failure reasons (`03 → §4`, Documented). A small **free-core** change comes first.
- **"We watch the AI's work, not people" does not hold in law, but the product stays sellable by design.** Run records lead to a labeller, a reviewer and git authors, so they are personal data. A view able to drill from a run to its starter is co-determined in Germany, and needs works-council consent in Austria and prior notice in France and Romania (`02 → §2`–`§5`). DX sells through this with a minimum group size and a works-council mode (`02 → §6`).
- **Form: option A first, C a close second.** Keep the developer Studio open and free; sell the manager view as a separate app that reads GitHub with the manager's own login. Losing free signing would cost only about €130–300 a year (`04 → §2`, `§5`).
- **What limits revenue is DevScene's team adoption, not the form or the licence** (`01` verdict, `04` verdict). No solo seller in the category publishes revenue; the honest indie scale found is Yaak's US$1,900 MRR a year after launch (`04 → §4`, Documented).

**Confidence:** high on vendor facts, prices, signing, merchants, GDPR and §87(1) no. 6; medium on the design rules and the vendor's legal role; **medium-low that managers would pay for the plan-tied metrics**, because no buyer was asked (`03` verdict).

---

## 2. The maintainer's question: work, not individuals?

The intent is right, and it should be the product's stance. The law looks at what the system *can* do, not what it is said to watch (`02 → §1`):
- **Personal data.** `run-analytics.json` itself has no login, but task prompts name the labeller (`scripts/remote-run.sh:280`), user-review files carry `## Review by @<login>`, and `DEVSCENE_RUN_ACTORS` and git authors fill in the rest (`02 → §2`, Documented). The branch success rate also scores the human who prompted and the human who reviewed.
- **Germany.** BAG 1 ABR 20/21 (Office 365, Rn. 30–31): a system "objectively suitable" to monitor performance is co-determined "whatever it says it watches" (Documented). Even an agreed ranking of individuals against a group average was struck down (1 ABR 46/15). Team aggregates can still count when pressure reaches small teams (1 ABR 6/94, headnote only, **Unverified**).
- **Elsewhere.** Austria needs consent for any system processing employee data (ArbVG §96a). France and Romania need notice and consultation; Romania's Law 190/2018 Art. 5 has a 30-day storage ceiling whose reach to GitHub reads is a **Lawyer** point. France's Conseil d'État upheld a minimisation breach for keeping per-person indicators 31 days (`02 → §5`, `§3.3`).
- **The EU AI Act** treats AI that evaluates worker performance as high-risk (Annex III 4(b)), so no model-written summary or ranking of people or teams (`02 → §3.4`; the dates the duties apply are open).
- **Not peculiar to DevScene.** GitHub's own commits, PRs and reviews are personal data, and the Claude Code, Copilot and Cursor admin analytics already report per user and per day (`03` → vendor table, Documented). What triggers the duties is a new purpose and a new system, not new data. So a customer whose works council has already agreed GitHub and Copilot still extends that agreement to the edition, as it would for Swarmia or LinearB (Inference, `02 → §1`). The design rules are the category's price of entry, and a local app that never receives the data is lighter here than SaaS (`02 → §3.2`, **Lawyer**).

**So:** sell it as "delivery quality of agent work, by team and repository", and make that a guarantee the product enforces, not a claim.

---

## 3. What the manager edition would be

**It sells** (Inference, from `03 → §6` and `01 → §6`):
- plan-tied outcomes across repositories: success rate shown with the share of branches actually reviewed, review cost per planned point, cost per planned point and phase;
- process friction: parks and wait time, stalls and gate rounds, once committed records carry them (`03 → §4`);
- trends by team, repository and month, and a static report export (HTML or PDF) for sharing without hosting (`04 → §5`).

**It does not sell:** seat usage, spend per user or agent PR counts that the vendors already show (`03 → §6`); enforcement such as budgets and approval rules, which must run inside DevScene's CLI and so stays free (DevScene stays free).

**Design rules it ships with** (`02 → §7`, Inference):
1. The run, team and repository are the units; no leaderboards, no per-person success rate or cost ranking.
2. A minimum group size *k*, set by policy (DX defaults to 3).
3. Drill-down to branch, starter and reviewer is a policy switch, off by default.
4. The policy comes from a signed or protected file the manager cannot quietly change, shown on every screen. **This is the hardest rule for a desktop app** and the one a works council tests first.
5. No vendor data path: no telemetry with record content, an offline key, scrubbed crash reports.
6. No own store; cached exports expire after 30 days by default.
7. Attendance-like fields (`active_ms`, `idle_ms`, `host_suspended_ms`, minute timestamps, personal rate-limit peaks) are excluded by default.
8. Symmetry: whatever a manager sees about runs, the people who started them see in the free Studio.
9. Per-member cost and budgets are a separate opt-in module, so a works council can agree to the team view without them.
10. A works-council pack: field list, DPIA template, employee notice, model agreement annex (**Lawyer** drafts).
11. The licence restricts use for individual appraisal without fixing the customer's purpose (**Lawyer**).
12. No model-generated evaluation of people.

**Anthropic's terms:** a view that only reads committed files, labels and comments makes no Claude call and holds no Claude credential, so it does not touch them (`01 → §6`, item 8, Inference). Redisplaying Anthropic's Admin or Analytics API data in a third-party app is an open question to add to the drafted Anthropic email (`03` OQ1).

---

## 4. Form, licence, signing and billing

**The options** (`04 → §5`):

| | A. Open Studio + separate paid manager app | C. Closed Studio, free developer tier, paid manager tier | B. Source-available Studio + key | D. Paid licence for official binaries | E. PTL: EE module in the CLI |
|---|---|---|---|---|---|
| DevScene stays free | Yes | Yes | Yes | Yes | **No** |
| Free SignPath signing | Kept (to confirm, OQ 3) | Lost | Lost | Unclear | Likely kept |
| Who can strip the gate | Nobody if closed | Nobody without cracking | Anyone, against the licence | Anyone, legally | Anyone, against the licence |
| Main cost | A second product | DevScene's front end closes | Studio leaves open source for a few screens | Weak enforcement | Breaks the brief |

- **A** keeps the developer side whole and sells only what a group needs, PTL's own line. The manager view is a different program anyway: managers have no CLI or WSL, so it reads GitHub directly (`04 → §1`, `§5`). Shared code may flow only from the open Studio into the closed app, never back, to keep SignPath (`04 → §2.1`).
- **C** is allowed by the brief and, since Studio has no users, takes nothing away. Its gate cannot be legally stripped. But DevScene's front end stops being open, and the app still needs a second, GitHub-only data path for managers (`04 → §5`).
- **Precedents.** Docker's company-size licence grew ARR "more than 4X", after Docker Desktop was everywhere. Lens closing its source and Insomnia 8.0's forced login drew backlash and forks. Obsidian dropped its work licence as "confusing". No manager-only desktop edition was found, a risk for A (`04 → §4`).
- **Signing.** Azure Artifact Signing is $9.99 a month, open to EU organisations but to individuals only in the US and Canada, so a Romanian PFA's eligibility is **Unverified**; OV certificates run €139–209 a year; EV gives no SmartScreen advantage since 2024; Apple's $99 a year applies in every option. A Microsoft Store spike could give free signing (`04 → §2`).
- **Billing.** Lemon Squeezy takes no new sign-ups and closes on 2027-03-31. Stripe Managed Payments supports Romania at about 5.7% + 1 lei on an EEA subscription; Paddle is 5% + 50¢. PTL's offline signed key, issued by hand at first, needs no server (`04 → §3`).

## 5. Pricing

- **Anchor:** $9–$59 per tracked developer a month; Swarmia's AI adoption and cost add-on is $5. A DevScene-only view sits at or below the bottom of that range (`01 → §6`).
- **Unit:** per organisation, in bands of developers who start runs (for example up to 10, 50, 250), with a free band for small teams. That combines fork 01's per-starter count (the category's norm, viewers free) with fork 04's per-organisation key. **Never per run** (SIL R4.3) (`01 → §6`, `04 → §6`).
- **Motion:** self-serve at a published price with a trial. A solo maintainer cannot run the sales-led annual-contract motion (`01 → §6`, Inference).
- **Free keys first**, as PTL proposed, with the later price stated in the key's terms (`04 → §6`).

---

## 6. Where the forks pull against each other

| Point | Forks | Resolution |
|---|---|---|
| How unique DevScene's metrics are | 01: "what no vendor shows"; 03, after review: vendors measure some agent outcomes | Use 03's narrower claim: the plan is the differentiator, not outcomes as such |
| Billing unit | 01: per starter; 04: per organisation in bands | Compatible: per organisation, banded by starters (§5) |
| A or C | 04: A first, C close second | Open, the maintainer's call (OQ 9). A keeps SignPath and an open front end; C is one app with a hard gate |
| The vendor's legal role | 02: stays out of controller and processor roles only with no telemetry, offline key, no support exports and no purpose fixed; rule 11 pulls toward fixing a purpose | Rule 11 restricts use, never defines purpose; **Lawyer** (OQ 1) |
| Policy lock on a desktop app | 02: the hardest rule; 04: offline key, no server | Signed policy file read from a repository the works council can see; test it with a works council (OQ 5) |
| A shared link or live dashboard | 01: managers expect one; 04, 07: hosting breaks the no-data-path rule | Static export first; a hosted view only under SIL's hosting weighing |

---

## 7. Risks

1. **No buyers yet.** The buyers are leads of teams already on DevScene, and there are none outside today. Read that as no promotion (SIL R3.7), but no build makes buyers appear.
2. **Vendors are moving in.** DX scores Claude Code sessions, Swarmia detects Claude Code PRs, Span sells "Harness Health" (`01 → §3`). DevScene's runs probably do not show in Swarmia by default, since they commit as `github-actions[bot]` (`01 → §5`).
3. **The policy lock** is the design point a works council tests first, and a desktop app has no server to enforce it (`02 → §7`).
4. **Success rate depends on how reviewers write** and reads 100% when no review happened; managers may distrust it (`03 → §4`).
5. **A second product** to build, sign and release, with no manager-only desktop precedent (`04` verdict).
6. **Platform changes.** Cursor became Grok Build in August 2026 (`03 → §1`); vendor dashboards change without notice.

---

## 8. What to do first

All Inference.

1. **Free core: one committed, versioned JSON record per branch**, or #494's run summary written JSON-first. It carries repository and branch, engine, start and end, final state, success rate and its inputs, whether a review happened, parks and wait time, stall restarts, failure reason, cost and the credential type that paid it (`03 → §4`). It helps the free Studio and DevScene's own users first, and it is the precondition for any paid view.
2. **Free Studio as planned**, adding rule 8's symmetry: each person sees their own runs' records.
3. **Test before building.** Offer the manager view, at a published price or as free keys with a stated later price, to the leads of teams that adopt DevScene, including through paid setup work (SIL's services route). Ask which unit they would pay by, and check whether DevScene runs already show in a vendor's agent view (`01` OQ 1–2).
4. **Build only on a written yes** (SIL → `## 9.`, item 6): then option A or C, the Microsoft Store spike, the Artifact Signing check, a merchant of record, and the **Lawyer** items (works-council pack, EULA, vendor role).
5. **Stop rule.** Drop the manager edition if three adopting teams' leads decline a priced offer, or if no adopting team has a second person starting runs by the time SIL's month checks fall. Step 1 is worth doing regardless.

---

## 9. Open questions

De-duplicated across the forks.

1. **Lawyer:** does a desktop app with no data path back to the vendor keep the maintainer out of the controller and processor roles (`02` OQ1)? The EULA, offline-key terms and the use restriction (`04` OQ5; `02 → §7`, rule 11).
2. **Lawyer:** Romania's 30-day ceiling for GitHub reads; whether team-only views with *k* ≥ 5 fall outside §87(1) no. 6; local or central works council; Dutch and Italian texts; when the AI Act's Annex III duties apply (`02` OQ2–4, OQ7–8).
3. **SignPath:** does the open Studio stay eligible beside a closed manager app that imports its code one way (`04` OQ1)?
4. **Microsoft:** does a Romanian PFA pass Artifact Signing's organisation validation; can a Store-packaged Electron app spawn `gh` and `git` and sell its own keys (`04` OQ2–3)?
5. **Works councils:** will one accept a signed policy file as the lock; does any vendor publish a works-council pack (`02` OQ5–6)?
6. **Anthropic:** may a third-party app redisplay Admin or Analytics API data? Add it to the drafted email (`03` OQ1).
7. **Vendors:** do DevScene runs show in Swarmia, LinearB or Jellyfish; would DX, Swarmia or Span ingest DevScene's records as a connector, making DevScene a data source rather than a competitor (`01` OQ2, OQ5)?
8. **Buyers:** would a lead who already pays for Claude Team, Copilot or Devin want a second dashboard for plan-tied metrics, by which unit and at what price; would they trust a reviewer-dependent success rate (`01` OQ1; `03` OQ7–8; `04` OQ7)?
9. **Maintainer:** A or C; under A, closed or public-EE source; which branch a manager view reads; whether #494 is JSON-first (`04` OQ6; `03` OQ5–6).
10. **Accountant and vendors:** Stripe Managed Payments against Paddle for a Romanian sole trader, payouts and e-Factura (`04` OQ4).

---

## 10. Verdict

Selling a manager edition of Studio while DevScene stays free is a coherent line with a real paid category behind it, at $9–$59 per tracked developer a month. But the vendors already give managers usage, spend and part of the agent outcomes, so the edition can sell only the plan-tied view that DevScene's records alone can produce. Those records need a small free-core change before any roll-up is possible. "We watch the AI's work, not people" does not hold in EU law, because runs lead to people. The edition stays sellable if it enforces team-level units, a minimum group size, a locked drill-down policy, no model evaluating people and a works-council pack. The best form is an open developer Studio plus a separate manager app that reads GitHub with the manager's own login; a closed Studio with a free developer tier is a close second, and signing and billing cost little either way. What decides revenue is whether teams adopt DevScene at all, so the order is the free record first, then a priced test with adopting teams' leads, and building only on a written yes. Confidence is high on the facts and the law's direction, and medium-low that managers would pay.

---

## 11. On top of Linear (added 2026-12-03)

Merged from forks `05`–`07`, written under [`_linear_brief.md`](_linear_brief.md). Inference unless marked.

### 11.1 What Linear is to the edition

| Role | Reading | Source |
|---|---|---|
| **Competitor** | Partly. Linear gives leads throughput, cycle time, plan health and its own agent's spend, priced into a $10 / $16 seat (Insights on Business, Dashboards on Enterprise). It documents no measure of the quality of agent work. Its cloud coding agent (Claude Code or Codex, since June 2026) competes with DevScene's free core, not with the paid view | `05 → §2`, `§4.2`, `§4.4`, `§7` (Documented) |
| **Surface** | Strong. Agents are free app users delegated issues; 42 are listed, and Linear says agents sit in 95% of paid workspaces. A delegation trigger needs an always-on endpoint (5 s / 10 s rules); polling a label from the watcher and API-key write-back need none | `05 → §4.1`, `06 → §3.2`, `§4.4`, `07 → §1.1` |
| **Data source** | Useful. Linear supplies the team, project and estimate keys the records lack (`03 → §4`), once the free-core record carries a Linear issue ID | `06 → §4.2` |
| **Sales channel** | Weak. The directory is discovery with no prices or billing | `05 → §7` |
| **Neighbours** | Swarmia, Jellyfish, DX, Span and minware read Linear; minware and Larridin already sell agent sessions, spend and cost per issue over it. Linear absorbed reporting (2023, 2025) and a coding agent (2026), so a paid Linear connector alone (SIL R5) is weak | `06 → §1`, `§2` |

**The differentiator narrows, it does not vanish.** For teams that estimate in Linear, "sized before the work" is no longer DevScene's alone, though Linear never sets an estimate against an outcome. Review cost, parks, gate rounds, the pre-PR review chain and cost per planned point stay DevScene's. The pitch for Linear teams: "what happened inside agent runs, against the plan you set in Linear" (`06 → §5`).

### 11.2 Form and pricing

- **Option A stays first, now for Linear-specific reasons**: a manager app reading GitHub + Linear with the manager's own keys needs no hosting, keeps rule 5 and carries the least exposure to Linear's terms, which bar products "competitive to the Service" (§2.2(g)) and allow API withdrawal at will (§2.3) (**Lawyer**; `05 → §5`, `06 → §4.2`).
- **New option F, a Linear agent app** (`@devscene` posting team-level reports), is the only Linear-native shape the market has tested (Larridin). It needs an always-on endpoint, routes data through the vendor unless each adopter hosts it (rule 5), and sits where §2.2(g) bites hardest. Second, open only if hosting and the terms are cleared (`06 → §4.2`).
- **Pricing unit:** "Linear teams covered" is a published, non-personal unit (Screenful's), compatible with §5's organisation bands. Two anchors compete, Linear's $10–16 seat and the category's $9–59; no source says which a lead uses (`06 → §4.3`, `07 → §1.2`).
- **Billing option to consider (maintainer, 2026-12-03; not a decision).** Developer seats stay free, and viewing the manager view is free too: no charge per manager. The company pays for the manager view per developer seat, counting the developers whose runs it covers. This follows the category's norm, billing per tracked developer with viewers free (`01 → §1`, `§6`), and Linear's choice to bill people, never agents or runs (`07 → §1.2`; R4.3). It fits §5's organisation bands, which would count the same seats.

### 11.3 How Linear makes money, and what transfers

Linear claims ARR above **$100M**, **40,000+** paying companies and **177%** net revenue retention, with about 170 people, profitable since a year after launch, a $99M employee tender at $2.5B and no primary raise (Saarinen, 2026-08-26, Documented company claims; headcount Unverified). It grew product-led on seats and added enterprise sales only in 2025; since June 2026 AI work is usage-priced, and whether tokens carry a margin is disputed between its docs ("no markup") and its COO ("a little bit on top", 2026-11-19) (`07 → §1.1`).

**Copyable now:** a free working tool whose first users convert by hand; never charging for what was free; the overview one tier above the tool; billing people, never agents or runs. **Not copyable:** expansion revenue (needs teams on DevScene), enterprise sales, compute margin (needs hosting). This confirms §4's line and §8's order: nothing in Linear's story suggests the edition sells before the free tool has teams (`07 → §1.2`).

### 11.4 Claude in the app

Linear runs Claude Code in its own cloud, never on the user's machine, on four routes: Linear's credits (default), a linked Claude organisation (Claude Marketplace), the customer's API key, or Bedrock or a custom endpoint (`07 → §2.2`, Documented). The default route on Claude models, where Linear pays, falls under the Claude Code legal page's "unless we've mutually agreed otherwise", so it most likely rests on an Anthropic agreement a solo vendor lacks (**Anthropic**; `07 → §2.3`).

**Studio's decision stands, for a corrected reason.** The terms allow more than Studio uses: the user's own unmodified `claude` on their own key, cloud credential **or subscription**, "including where a platform hosts Claude Code". Linear offering no subscription sign-in is its choice, not the terms'. What keeps Claude out of Studio is its security rule never to spawn `claude` and Issue #1's "no embedded chat", which this research does not reopen; Studio's docs should cite those as the reason. The manager edition makes no Claude call, so nothing changes for it (`07 → §2.4`).

### 11.5 Per-person data

Linear's Insights charts any issue measure by Assignee on Business, exports CSV and shares links to the whole workspace; admins see AI spend per user; no setting restricts slicing or sets a group size, and Linear publishes nothing on works councils (English and German searched) (`07 → §3.1`, `§3.2`, Documented). Delegating to an agent sets `delegate` and keeps the human assignee, so **any DevScene figure written into a Linear field or label becomes a per-person chart** outside the policy lock: never write success rates or costs into Linear (`05 → §6`, `06 → §3.3`, `07 → §3.3`).

Linear is no model for the edition: a tracker's per-person view is a side effect, an oversight view's is its purpose (`02 → §4`). The comparators are DX (anonymity threshold, works-council mode, a support-only re-enable that works as a lock) and Swarmia (a per-person view switched off by the vendor on request). **Follow `02`, not Linear**: ship rule 4's protected-repository policy file first, add signing if a works council asks (**Lawyer**; `07 → §3.3`). A works-council pack stays a differentiator; no one publishes one.

### 11.6 What changes in §8 and §9

- **§8 step 1** gains one field: the Linear issue ID, carried from the task prompt's provenance into the per-branch JSON record, when a run started from a Linear issue (`06 → §4.2`).
- **§8 step 3** asks leads of Linear teams too, and asks which price anchor they use (`06` OQ7).
- **New open questions:** is a manager-analytics app "competitive to the Service" under §2.2(g) (**Lawyer**, `05` OQ1); can Linear Automations call `repository_dispatch` with custom headers, removing the need for a relay (test, `06` OQ2); does Linear hold an Anthropic agreement for its default route, and can a solo vendor join the Claude Marketplace (**Anthropic**, `07` OQ1, OQ3); can a Linear admin restrict slicing by Assignee (test workspace, `07` OQ6).

**Verdict.** Linear does not change the edition's direction; it sharpens it. Linear is mainly a surface and a data source, partly a competitor on throughput and plan health, and no sales channel. Its own business, product-led seats with the overview one tier up, is the same line the edition takes, at a scale DevScene does not have. Option A stays first, F is a hosted second, the differentiator narrows to what happens inside runs, and DevScene figures stay out of Linear's fields. Confidence: high on Linear's documented product, terms and routes; medium on revenue and fit; low on buyers, as before.
