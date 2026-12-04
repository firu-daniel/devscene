# Team features research — Licensing by placement

**Who reads this:** the maintainer deciding where team features live (H, S, P or G) while the licence stays open, and the synthesis author. **It owns:** which code would carry the paid value under each placement; the licence options for that code; what each licence stops and does not stop against "clone, strip the key, resell"; enforcement cost for one maintainer; adoption and fork precedents; relicensing mechanics for this repository and Studio as they stand on 2026-12-04; which placement keeps the most licence options open. **It does not own:** where each feature must be enforced (fork 01), the standalone harness (fork 02), market precedents for where team features sit and what earns (fork 03). It builds on SIL-04 (`docs/scene-integration-layer-research/04-licensing-delivery-constraints.md`), SIL-11 (`…/11-relicensing-and-past-decisions.md`), SME-04 (`docs/studio-manager-edition-research/04-studio-form-and-licence.md`) and PTL (`docs/paid-team-layer-research.md`). It applies their licence sort to team code rather than repeating it.

**This is not legal advice.** Points marked **Lawyer** need a lawyer before any licence text, contract or sale.

## How this was researched

A supervised session on 2026-12-04; every web source was retrieved that day. Route: this branch at `816b37c6` (`chore_team_features_research`, cut from `dev`), Studio read-only at `/Users/daniel/Work/devscenestudio` (`dev` = `5dd40a4`); `git log`, `gh api` GETs (collaborators, pull requests, forks), `gh issue view 28`, `npm view` and an `npm pack devscene@0.7.2` listing in the session scratchpad; primary licence texts (GitLab EE, PostHog EE, n8n `LICENSE.md`, Elastic License 2.0, BSL 1.1, PolyForm Shield, AGPL-3.0 via opensource.org, the DCO, fcl.dev); vendor announcements (Cal.com, Elastic, Grafana, n8n, the Linux Foundation on OpenTofu) and press coverage (Redis, IBM/HashiCorp).

Three kinds of statement, as in PTL → `## How this was researched`: **Documented** (a source states it: URL, command, or `path:line` / `path → ## heading`), **Inference** (this fork's conclusion), **Unverified** (only secondary sources, or sources disagree).

Framing applied: R4.1 (`docs/scene-integration-layer-research/README.md:39`) — copies already received keep Apache, but that is "a cost of the current licence, not a block on the route"; no placement is ranked down for it here.

Failed or empty: `gnu.org/licenses/agpl-3.0` (`.txt` and `.html`, connection reset; opensource.org's copy used); `docs.n8n.io/sustainable-use-license/` (404); `fsl.software` lists no adopters. Searched without result: any court ruling on removing a licence key from source-available code (as SIL-04 found); any published revenue figure tied to a licence change at a solo vendor; any CLA or DCO in either repository.

---

## 1. Where the paid value sits under each placement

R4.2 (`docs/scene-integration-layer-research/README.md:40`) states the 2026-11-30 reason: anyone can "clone the repository, strip the key, repackage the product and resell it". That is a statement about Apache-2.0 code. So the first question per placement is: **which code carries the paid value, and which code enforces?**

| Placement | Code that carries the paid value | Code that enforces | Licence today |
|---|---|---|---|
| **H** | Team config, policy evaluation and approval gates in `cli/`, the plugin, and workflow templates `init` writes into the adopter's repository | The same code | Engine Apache; team code not written |
| **S** | Studio's role, approval and team screens, and any store they keep | Studio, if anything (fork 01: possibly advisory only) | Studio Apache-2.0 (`devscenestudio/package.json:8`); team code not written |
| **P** | Studio's roles, role-to-permission mapping, approval UX, team views, analytics, audit | Harness primitives on the adopter's Actions | Paid part as S; primitives Apache |
| **G** | GitHub's own plans | GitHub | n/a |
| **Hosted gate** (added) | A maintainer-run GitHub App posting a required status check or recording approvals | The service | No source licence needed |

**Inference:**
- **Under H**, PTL already names the weak point: "Checks in the customer's repository are shell scripts the customer can edit" (PTL → `### How option A sits in the repository`, **Where team features reach**). A licence on a file `init` copies into someone else's repository is an odd object: the adopter holds, edits and commits it (**Lawyer**).
- **Under S and P**, the paid code sits in Studio, which has no release and no users (§4.2); its licence is still free to choose.
- **Under P**, the gate is not the paid code. The primitive reads a config value, an actor list or a GitHub signal, and a team can set any of those by hand or with a script, without Studio. What P can charge for is Studio's views, mapping UX, analytics and audit, not control (§3).
- **Under G**, DevScene has no paid code of its own beyond what it adds on top, which then sits as under S or P.

---

## 2. What each licence stops, for new team code

The three threats are different. The column "Use inside one company without paying" is the one that costs revenue; "resell" is the one R4.2 names. Nothing here reaches code already shipped under Apache (§4).

| Licence | Use inside one company without paying | Resell or redistribute | Converts to open | Source (Documented) |
|---|---|---|---|---|
| **Apache-2.0** | Allowed | Allowed, under any name but the mark | — | `LICENSE:66-71`, `LICENSE:137-140` |
| **EE folder** (GitLab, PostHog) | Breach: "may only be used in production" with a subscription; dev and test free | Breach: "forbidden to copy, merge, publish, distribute, sublicense, and/or sell" | No | https://gitlab.com/gitlab-org/gitlab/-/raw/master/ee/LICENSE; https://raw.githubusercontent.com/PostHog/posthog/master/ee/LICENSE |
| **Commercial with source** (Sidekiq) | Breach without a licence | Breach | No | SIL-04 → `### 2.1`, `### 3.1` |
| **n8n `.ee.` + Sustainable Use** | `.ee.` files need "a valid n8n Enterprise License"; the rest allows internal business use | Sustainable Use: distribution "free of charge for non-commercial purposes" | No | https://raw.githubusercontent.com/n8n-io/n8n/master/LICENSE.md |
| **Elastic License 2.0** | Allowed, except that stripping is a breach: "You may not move, change, disable, or circumvent the license key functionality", nor remove functionality it protects | Unmodified copy allowed; stripped copy a breach; hosting "as a hosted or managed service" a breach | No | https://www.elastic.co/licensing/elastic-license |
| **Fair Core License** | Allowed, except key-gated features: it has "provisions that protect those features from unauthorized access" | Competing use a breach | Yes, two years, Apache or MIT | https://fcl.dev/ (licence text not read; drafted by Heather Meeker, used by Keygen) |
| **BSL 1.1** | Breach outside the Additional Use Grant ("non-production use") | Breach; violation ends rights "for the current and all other versions" | Yes, at most four years | https://mariadb.com/bsl11/ |
| **PolyForm Noncommercial** | Breach for any business, a solo developer at work included | Allowed for noncommercial use | No | SIL-04 → `### 2.1` |
| **PolyForm Small Business** | Allowed under 100 people and US$1M; breach above | Allowed within the threshold | No | SIL-04 → `### 2.1` |
| **FSL** | Allowed | Breach if it competes ("anything … except undermine its producer") | Yes, two years | https://fsl.software/ |
| **PolyForm Shield** | Allowed | Breach if it "competes with the software", free products included | No | https://polyformproject.org/licenses/shield/1.0.0 |
| **AGPL-3.0 + commercial** | Allowed: "You may make, run and propagate covered works that you do not convey, without conditions" | Allowed with source; §13 adds an offer to network users of a modified version | — | https://opensource.org/license/agpl-v3 |
| **Closed (EULA), binary only** | Needs reverse engineering, then breach | Infringement | No | Inference; **Lawyer** for the EULA |

**Inference (this applies SIL-04 → `### 2.1`'s sort to team code; it does not change it):**
- **Unpaid internal use is a breach** under EE, commercial-with-source, BSL, PolyForm Noncommercial, PolyForm Small Business above its threshold and a closed binary; **only key-gated parts** under ELv2 and FCL. FSL, Shield, AGPL and Sustainable Use leave it free.
- **FCL is the Fair Source answer to R4.2**: stripping a key-gated feature is a breach, and each version still converts after two years. That conversion is PTL's stated objection to FSL (PTL → `### How option A sits in the repository`, **Rejected: FSL**). Under R4.1 a converted old version is a cost, not a block: it is the same as the Apache 0.7.x line.
- **AGPL does nothing here.** DevScene and Studio run on the customer's machines and Actions; nobody uses them "remotely through a computer network" in §13's sense. That would change only if Studio gained a hosted view. AGPL plus commercial earns only from companies that ban AGPL, such as Google: "Code licensed under the GNU Affero General Public License (AGPL) MUST NOT be used at Google" (https://opensource.google/documentation/reference/using/agpl-policy). How many DevScene adopters have such a policy: no evidence found.
- **Enforcement in practice is unchanged** from SIL-04 → `### 2.2`: a DMCA notice per public fork, an unregistered mark, thin damages, internal use invisible without phone-home. A licence buys the compliance of companies that pay once asked.

**A closed Electron binary (Inference).** Studio is Electron (SME-04 → `## 1.`), which ships its JavaScript in an archive any user can unpack. A closed licence moves stripping from "edit a file you may read" to "reverse-engineer a binary", which stops casual stripping and makes redistribution plainly infringing. It does not stop a rival writing its own team UI against the open `--json` contract. **Lawyer:** whether EU or Romanian rules on circumventing technical protection reach a patched licence check.

---

## 3. Placement by placement

### H — harness owns

| Licence option | Effect | Cost |
|---|---|---|
| Apache-2.0 | No paid value in the shipped versions; a later version may move the team code to EE, FCL or closed (R4.1) | None now; matches 2026-11-30 |
| EE or FCL folder in `cli/`, plugin and templates (PTL option A) | Using the gate without paying is a breach; the gate itself is the licensed code | Paid code in DevScene, against 2026-11-30 (revisable, R4.2); compound npm `license` field; a CLA for that folder; templates copied into adopters' repositories under that licence (**Lawyer**) |
| BSL or PolyForm for the whole harness | Company use paid | The run engine stops being open source |

**Inference:** H is the only placement where the gate itself can be licensed code, so it is the only one where "use the approval gate without paying" is a breach. Its licensing problem is where the gate runs: in Actions workflows and scripts the adopter holds and edits, so the licence carries the whole weight. And GitHub-native checks (fork 02) give a team a free gate of its own in the same repository.

### S — Studio owns

| Licence option | Unpaid use | Resell | SignPath free signing | Source |
|---|---|---|---|---|
| A. Open developer Studio + separate team app (closed, EE or FCL) | Closed: reverse engineering; EE or FCL key: breach | Unlawful | Likely kept for the developer Studio; ask SignPath | SME-04 → `## 5.`, OQ1 |
| B. Studio under ELv2, FCL or EE, key unlocks team screens | Breach (key-gated) | Stripped copy unlawful | Lost | SME-04 → `## 5.`; `devscenestudio/research/product-startup-research/09-anthropic-terms-licensing.md:212` |
| C. Studio closed, free developer tier, paid team tier | Reverse engineering | Unlawful | Lost; €130–300 a year for paid signing | SME-04 → `### 2.2` |
| D. Source open, paid licence for official binaries (Yaak) | Allowed by building from source | Allowed | Unclear | SME-04 → `## 4.` |

**Inference:** S has the widest licence menu, because Studio's team code does not exist and Studio was never released. Its weakness is enforcement: if fork 01 finds a Studio-only permission advisory once a run starts from a label or mention, S sells a view, not control. A free rival view over the open contract is then a substitute, not an infringement.

### P — primitives split

**Paid value:** Studio's views, mapping UX, analytics and audit. **Free:** neutral primitives in the harness (start allowed, wait for an approval signal, statuses), under Apache.

**Inference:**
- **Licence menu:** as S for the paid part; the harness stays Apache, so the 2026-11-30 decision holds unchanged.
- **The gate is not chargeable.** The approval or permission check is Apache and reachable without Studio. A rival or the team itself can write a mapping or a script that sets the signal. That is PTL's risk, "a free core that already does everything a team needs" (PTL → `### What a team pays for`), moved to primitives. The paid part is protected by being first and better (SIL-04 → `### 4.2`).
- **So R4.2 is met under P only for what P sells**: Studio's code, under a closed, EE or FCL licence. P is not "a governance variant that holds against clone-strip-resell" for the gate; it bets that teams pay for views and audit rather than for control.
- **Keep primitives neutral.** A primitive that carries role names, role-to-permission tables or approval policy moves paid value into the shipped Apache versions. Under R4.1 a later version could move it back, at the cost of a public removal; deciding first is cheaper.
- **No key in the adopter's repository.** Under P the only key check, if any, lives in Studio; H's template problem does not arise.

### G — GitHub owns

**Inference:** every DevScene licence stays as it is; nothing to strip. DevScene earns only from what it adds on top, which sits as under S or P. G combines naturally with P: primitives read GitHub signals (environments with required reviewers, rulesets, labels only some roles may apply).

### Hosted gate (added; Inference, ranked as an option, not recommended)

A maintainer-run GitHub App that records approvals and posts a required status check would put the paid gate where no adopter holds the code. "Strip the key" does not arise, and "a service needs no source licence" (SIL-11 → `## 3.`, hosted row). It sits on the Actions and label path fork 01 treats as the real enforcement point. Its costs are the operator risks of `docs/scene-integration-layer-research/07-hosting-reconsidered.md` (credentials, GDPR processor duties, one person's support) and a check against Anthropic's terms, though a gate that never calls Claude or touches Claude credentials is plausibly outside the money-path rules (SIL-04 → `### 4.6`). An adopter with admin rights can still remove the required check (fork 01/02). It is the only shape where the gate is both enforced and chargeable without a licence on the customer's machine.

---

## 4. Relicensing mechanics today

### 4.1 The harness repository

| Fact | Source |
|---|---|
| 319 commits at `816b37c6`, all with author "Firu Daniel"; committer GitHub for 311 (squash merges), the maintainer for 8; no merges; no `Signed-off-by` | `git log --all --format='%an|%cn'`; `git log --merges` → 0 (Documented) |
| One collaborator, `firu-daniel`, admin | `gh api repos/firu-daniel/devscene/collaborators` (Documented) |
| The most recent 100 of 531 PRs: 99 by `firu-daniel`, 1 by Dependabot (#367, open, unmerged); the full outside-PR history (#208, #256, closed unmerged, no verbatim reuse) | `gh api …/pulls?state=all`; SIL-11 → `## 1.` (Documented) |
| No CLA, no DCO; inbound contributions take Apache under §5 | `CONTRIBUTING.md:9`; `LICENSE:130-136` (Documented) |
| "Copyright 2026 Firu Daniel"; §4(d) makes derivatives carry NOTICE | `NOTICE:2`; `LICENSE:106-119` (Documented) |
| npm `devscene` 0.7.2, 2026-11-30, Apache-2.0, 358 files, **87 under `dist/python/`: `graphscene` and `devscene-flow-host`**; still the latest release | `npm view devscene time`; `npm pack devscene@0.7.2` listing (Documented) |
| Two public forks (2026-10-28, 2026-11-04) | `gh api repos/firu-daniel/devscene/forks` (Documented) |

**Inference:**
- **SIL-11's window has closed.** SIL-11 (2026-11-29) said the Python packages were "in no npm release yet" and that a change for their future versions is "cheapest before" the first release that ships them. 0.7.2 shipped both the next day. Under R4.1 that is a cost, not a block: future versions can still be relicensed by the maintainer alone.
- **Two steps of distribution.** `dev` is a public branch, so a merge is already distribution under Apache to anyone who clones. An npm release is a separate step that reaches registries and mirrors. Licensing a team module differently is cheapest before its first merge, and cheaper still before its first npm release.
- **Sole human author**, so future versions can be relicensed without consent (SIL-11 → `### 2.1`). Apache §4's last paragraph (`LICENSE:123-128`) lets "additional or different license terms" apply to derivative works "as a whole", so the maintainer's own Apache code may sit inside a later EE, FCL or closed version, with NOTICE kept (**Lawyer** to confirm the wording).

### 4.2 Studio

| Fact | Source |
|---|---|
| Apache-2.0, `"private": true`, 0.0.1, author "Firu Daniel"; no GitHub release; not on npm | `devscenestudio/package.json:2-9`; `devscenestudio/NOTICE:1-2`; `gh release list` → empty (Documented) |
| 22 commits across all refs. Authors: "Firu Daniel" and **`admin-devscene <admin.devscene@gmail.com>`**, who authored four merged PRs (#21, #23, #26, #27, 2026-12-03/04), including the shared domain with `columnOf` (#21); `b8f74bf`, an off-`dev` commit for #27, has `admin-devscene` as author and committer | `git log --all --format='%h %an|%cn'`; `gh api …/pulls?state=all` (Documented) |
| `5dd40a4` (#27, authored by `admin-devscene`) carries `Co-authored-by: Firu Daniel`; three commits carry `Co-authored-by: github-actions[bot]` | `git log --all --format=%B` (Documented) |
| `admin-devscene`: GitHub account created 2026-11-27, write access to Studio | `gh api users/admin-devscene`; `…/devscenestudio/collaborators` (Documented) |
| No `CONTRIBUTING`, CLA or DCO; public since 2026-11-24 (D2); no forks, no stars | repository listing; `devscenestudio/research/product-startup-research/10-recommendation.md:228`; `gh repo view` (Documented) |

**Inference:**
- **Whose is `admin-devscene`?** **Unverified.** Its creation date, write access and the maintainer's co-author line on #27 suggest the maintainer's own account for harness runs. If so, Studio has one copyright holder and can be relicensed or closed now. If another person or entity controls it, their four PRs came in under Apache §5 and GitHub's Terms §D.6 (SIL-11 → `### 2.1`), with ownership staying theirs; a closed Studio reusing that code needs an assignment or a rewrite (**Lawyer**).
- **AI authorship** weighs on Studio as on the harness (SIL-11 → `### 2.2`). A restrictive licence protects only what copyright protects; a closed binary also relies on not handing out the source (**Lawyer**).

---

## 5. Precedents

HashiCorp/OpenTofu, Elastic, Redis and Sentry are in SIL-11 → `### 2.4` and SIL's fork 03; the facts used here are: OpenTofu became a Linux Foundation project on 2023-09-20 (https://www.linuxfoundation.org/press/announcing-opentofu, search summary) after Terraform moved to BSL, and IBM closed its US$6.4B purchase of HashiCorp with Terraform still BSL (https://www.theregister.com/2025/02/28/ibm_hashicorp_deal_closing/, secondary); Elastic added AGPL on 2024-08-29 "as another license option next to ELv2 and SSPL" to use "the term Open Source" again (https://www.elastic.co/blog/elasticsearch-is-open-source-again); Redis 8 added AGPLv3 on 2025-05-01 (https://www.theregister.com/2025/05/01/redis_returns_to_open_source/, secondary). New rows:

| Case | What changed | Source (Documented) |
|---|---|---|
| **n8n** | Apache + Commons Clause to Sustainable Use on 2022-03-17, because the old arrangement "created some ambiguity and confusion, and it wasn't as permissive as we'd like"; paid features in `.ee.` files | https://blog.n8n.io/announcing-new-sustainable-use-license |
| **Grafana** | Apache to AGPLv3 on 2021-04-21; "plugins, agents, and certain libraries" stayed Apache | https://grafana.com/blog/2021/04/20/grafana-loki-tempo-relicensing-to-agplv3/ |
| **Cal.com** | AGPL with a source-available `/ee` from 2021; on 2026-04-15 the commercial edition went closed and the open part became Cal.diy under MIT, without "Organizations and Teams, including PBAC", "Insights" or "Booking Audit" | https://cal.com/blog/cal-diy-open-source-to-closed-source |

**Inference:**
- **Every fork followed a licence change to code people already used** (Terraform, Elasticsearch, Redis). None followed a new, separately licensed module or app, matching SME-04: backlash follows taking away, not charging.
- **Cal.com is the nearest shape to P/S.** Teams, permission-based access control, insights and audit are the brief's team features; Cal.com moved them from public source-available to closed, beside a permissive open core. One case, hosted, no revenue effect published.
- **Contributors:** none merged in either repository, so none at risk. A CLA before the first outside merge keeps every option open (SIL-11 OQ6); a DCO grants nothing beyond "the open source license indicated in the file" (https://developercertificate.org/).

---

## 6. Which placement keeps the most licence options open

| | H (Apache) | H (EE or FCL) | S | P | G | Hosted gate |
|---|---|---|---|---|---|---|
| Harness stays Apache and free (2026-11-30) | Yes | No | Yes | Yes | Yes | Yes |
| Gate itself chargeable | Later versions only (R4.1) | Yes | Only if Studio enforces (fork 01) | No | No | Yes |
| Views, analytics, audit chargeable | Later versions | Yes | Yes | Yes | Yes, in Studio | Yes |
| Close or source-available Studio later | Yes | Yes | Yes | Yes | Yes | Yes |
| SignPath for the developer Studio | Yes | Yes | With option A | With option A | Yes | Yes |
| Move enforcement into the harness later | There | There | No seam | Primitives are the seam | Via GitHub signals | n/a |
| Operator risk | None | None | None | None | None | Yes |

**Inference:** two different things are being optimised, and licensing does not pick between them alone.
- **For keeping options open, P leads.** The harness stays Apache; paid-relevant logic lands first in Studio, the codebase whose licence is entirely free; the primitives are the seam if evidence later favours an EE or FCL module in the harness or a hosted gate. S keeps nearly as many but has no seam.
- **For charging for control, H with an EE or FCL folder (or a hosted gate) leads.** It is the only self-run shape where unpaid use of the gate is a breach. Its costs are the 2026-11-30 decision (revisable) and a check in templates the adopter edits.
- **Which matters depends on what teams pay for**, views and audit or control, and fork 03 and a test with teams answer that, not licensing. Under R4.1 neither choice is irreversible: a later harness version can move a primitive or a team module under another licence.

---

## Proposed decision

Text for an issue:

1. **Decide the licence of team logic before it is merged, and build it first in Studio (placement P).** Roles, role-to-permission mapping, approval policy, team views and per-member budgets start in Studio, whose licence is still open. *Reason:* `dev` is public, so a harness merge is distribution under Apache; deciding first is cheaper than moving code later, though R4.1 makes later moves possible (§4.1). This is a sequencing preference, not a rule that team logic may never enter the harness.
2. **The harness owns product-neutral enforcement primitives under Apache-2.0** (fork 01's list), with no role names, mapping tables or approval policy. *Reason:* enforcement on Actions needs them; neutral primitives carry no paid value (§3 P). Consequence stated plainly: under P the gate is free, and only Studio's views, mapping UX, analytics and audit are chargeable.
3. **Keep two paid routes open, and name the licences for each.**
   - Studio's team code: option A (open developer Studio plus a separate closed, EE or FCL team app, SignPath likely kept) or option C (closed Studio, free developer tier).
   - If evidence shows teams pay for control: an EE, FCL or commercial-with-source team module in the harness (PTL option A), or a hosted gate.
   - Not candidates for either: FSL, PolyForm Shield, Sustainable Use, AGPL; they leave unpaid internal use free (§2). *Reason:* R4.2's test is met legally for new code by EE, commercial-with-source, BSL, PolyForm Noncommercial, ELv2 or FCL (key-gated parts) and closed; practically by buyer compliance only (SIL-04 → `### 2.2`).
4. **Before Studio's licence can change:** confirm who controls `admin-devscene`; if not the maintainer, obtain an assignment for #21, #23, #26 and #27 or rewrite them. Add a CLA (not a DCO) to both repositories before the first merged outside contribution. *Reason:* §4.2; SIL-11 OQ6.
5. **For Studio #28's wording.** #28 says the harness "reports run statuses and has no knowledge of columns, roles or approvals" and "cannot know about roles, permissions or approvals" (`gh issue view 28`). An approval-wait primitive conflicts with "approvals". Proposed wording: "Studio owns board columns, card placement, roles, role-to-permission mapping, approval policy and team views. The harness reports run statuses, may enforce product-neutral primitives such as waiting for an approval signal, and does not know who may give it, nor any role or column."

## Open questions

1. **Maintainer:** is `admin-devscene` your own account? If not, who controls it?
2. **Lawyer:** what licence a template `init` writes into an adopter's repository carries, and whether editing it to remove a check breaches an EE or FCL licence (H only).
3. **Lawyer:** whether patching a licence check in a closed Electron app is a circumvention offence under EU or Romanian law, beyond a breach of the EULA.
4. **Lawyer:** how an EE, FCL or closed version reusing the maintainer's earlier Apache files must carry NOTICE or Apache text.
5. **Lawyer:** how much agent-written Studio code copyright protects (SIL-11 OQ2, applied to Studio).
6. **SignPath Foundation:** does the developer Studio stay eligible next to a separate closed team app that imports its open code one way (SME-04 OQ1)?
7. **A test with teams (fork 03 for priors):** do teams pay for control (the gate) or for views and audit? Do they ban AGPL or require an OSI licence?
8. **Fork 01:** which primitives the harness needs, so the "neutral primitive" line can be checked item by item; and whether a hosted required check survives an adopter with admin rights.

## Fork verdict

Licensing keeps the maintainer's lean available, but it does not decide it, and it splits along what teams pay for. Placement P, with neutral Apache primitives in the harness and role and approval logic in Studio, keeps the most licence options open and leaves the 2026-11-30 decision untouched. But under P the gate itself is free: what can be charged is Studio's views, mapping UX, analytics and audit, so P meets R4.2 only for Studio's code, not for control. The only self-run shape where unpaid use of the gate is a breach is H with an EE, FCL or commercial module, at the cost of paid code in DevScene and a check in templates the adopter edits; a hosted gate does the same without a licence, at operator risk. For new code, EE, commercial-with-source, BSL, PolyForm Noncommercial, ELv2 and FCL (key-gated parts) and a closed binary all make the protected use a breach; FSL, Shield, Sustainable Use and AGPL do not. Enforcement for a solo maintainer remains buyer compliance and the trademark under every placement. Studio's licence is open to any form, pending the `admin-devscene` question, and SIL-11's window for the Python packages closed with 0.7.2, a cost under R4.1, not a block. Confidence: high on licence texts and repository facts; medium on P as the option-keeping choice; low on which paid route earns, for which no evidence was found.

## Review response

Review: `reviews/04-licensing-by-placement.md`. Each finding was re-checked before it was applied.

- **MF1 (licence menu):** applied. Checked fcl.dev (key-gated protection, two-year conversion, Meeker, Keygen). FCL, PolyForm Noncommercial, PolyForm Small Business and commercial-with-source rows added to §2; FCL added to §3 H and S; the "only …" sentence corrected and "sharpens SIL-04" dropped; decision 3 restated.
- **MF2 (R4.1 framing):** applied. Checked `README.md:39`. "Permanent" and "free for ever" removed; H's remaining cost is the editable template; decision 1 is now a sequencing preference; §6 cell reads "later versions only (R4.1)"; R4.1 stated in the method section.
- **MF3 (R4.2 under P and S):** applied. §1, §3 P, §6 and the verdict now say the gate is free under P and only Studio's views, UX, analytics and audit are chargeable. Re-checked the ranking: P leads on keeping options open, H with EE or FCL (or a hosted gate) on charging for control; the verdict no longer says licensing favours P outright.
- **SF1 (ELv2 row):** applied, after re-reading the limitations: unmodified copy allowed, stripped copy a breach, hosting a breach.
- **SF2 (#28 quote):** applied. Checked the issue body; both sentences quoted exactly; wording proposed with "approval policy" and "does not know who may give it".
- **SF3 (hosted gate):** applied as an added placement row in §1, a §3 subsection and a §6 column, labelled Inference, with operator risk, Anthropic terms and the admin-removal caveat.
- **SF4 (web claims):** applied. Elastic "binaries unchanged" removed; OpenTofu date now cited to the Linux Foundation press release (via search summary, 2023-09-20); n8n quote corrected from the blog and marked Documented.
- **SF5 (merge versus release):** applied. §4.1 separates public-on-merge from npm release; 0.7.2 noted as still the latest.
- **SF6 (Studio authorship):** applied. 22 commits across refs, `b8f74bf` and the `Co-authored-by: Firu Daniel` line on `5dd40a4` added, and the latter used in the `admin-devscene` inference.
- **NtH1 (length):** applied in part. §5 reduced to a pointer plus three new rows, and some rows and bullets cut, but the rows MF1 and SF3 asked for add length: about 4,300 words before this section and 4,800 with it (`wc -w`, URLs and tables included).
- **NtH2 (PR sample):** applied: "the most recent 100 of 531", with SIL-11 for the full history.
- **NtH3 (column header):** applied: "Use inside one company without paying".
- **NtH4 (AGPL and a hosted view):** applied in §2.
