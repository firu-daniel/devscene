# Scene integration layer research — Licensing, delivery and the closed-bridge constraints

**Who reads this:** the maintainer choosing the free / paid line, and fork 05's author. **It owns:** what each licence stops once anyone can clone, rename and give the code away; what enforcement rests on; option B (private delivery, source to paying teams); an answer to each constraint in #497's lead "The constraints the closed-bridge idea runs into"; a customer-run PostgreSQL. **It does not own:** the library comparison (fork 01), the flow-host module map (fork 02), fork and sponsorship precedents (fork 03), the recommendation (fork 05). It builds on `docs/paid-team-layer-research.md`, cited as **PTL**.

**This is not legal advice.** Every point marked **Lawyer** must be confirmed by a lawyer before any licence text, contract or price is published.

## How this was researched

A supervised session on 2026-11-29; every web source was retrieved that day, and its URL is given where it is used. Route: primary licence texts; official policy pages (SignPath, GitHub, npm, PyPI, Polar, PostgreSQL, US Code); Anthropic's legal, SDK, terms and help-centre pages; EU legal texts, through mirrors where EUR-Lex failed; this repository at `39db386a` and `origin/dev`.

Three kinds of statement, as in PTL → `## How this was researched`:
- **Documented:** a source states it (URL, or `path:line` / `path → ## heading`).
- **Inference:** this fork's own conclusion.
- **Unverified:** only secondary sources say it, or sources disagree.

No court ruling on circumventing a licence key under BSL, ELv2 or a similar licence was found; searches by those names returned only adjacent open-source cases.

---

## 1. What is already given away

| Item | Fact | Source |
|---|---|---|
| Repository licence | Apache-2.0 at the root; `NOTICE` names the maintainer as copyright holder | `LICENSE`, `NOTICE` (Documented) |
| npm | `devscene` 0.7.0 and 0.7.1 published 2026-11-13, `license: Apache-2.0` | `npm view devscene` (Documented); `cli/package.json:5` |
| `graphscene/` | First commit 2026-11-19 (#429), on public `origin/dev` | `git log` (Documented) |
| `devscene-flow-host/` | First commit 2026-11-23 as `devscene-runtime` (#454), renamed the same day (#457), on public `origin/dev` | `git log` (Documented) |
| Per-package licence metadata | None of the three `pyproject.toml` files has a `license` field, and none of the three packages carries its own `LICENSE` file | the manifests (Documented) |
| Authorship | 300 of 300 commits at `39db386a` by the maintainer (`git rev-list --count`); inbound contributions take Apache-2.0 under its section 5 | `git log`; `CONTRIBUTING.md:9` (Documented) |

**What the grant gives (Documented).** Apache-2.0 §2 grants a "perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license" to reproduce, modify, sublicense and distribute; its only termination is §3's, of the patent grant on patent litigation (https://www.apache.org/licenses/LICENSE-2.0).

**Inference:** anyone may fork `dev` as it stands, rename it and give it to any company free, for ever: all of GraphScene and the flow host, the walker and planning driver, and everything 0.7.x ships. No later licence change reaches those copies (PTL, **No expiry.**).

**What it does not give (Documented).** §6 grants no right to the licensor's "trademarks, service marks, or product names". So a fork cannot take the name, if it is protected as a mark (§2.2). **Inference:** each package published on its own (#425) needs its own `license` field and `LICENSE` file.

---

## 2. What each licence stops, and what enforces it

### 2.1 The licences

Test: one person clones the code, renames it and offers it free to teams or their own employer. What becomes unlawful? (Apache-2.0: nothing but the name, §1.)

| Licence | Permits | The free rename breaks | Company use paid? | Source (Documented) |
|---|---|---|---|---|
| **BSL 1.1** | Non-production use; production only within the licensor's "Additional Use Grant" | Production use outside the grant; violation terminates rights for "the current and all other versions" | Yes, outside the grant, until each version's Change Date (at most four years), then usually Apache | https://mariadb.com/bsl11/ |
| **FSL-1.1-ALv2** | "any purpose other than a Competing Use", internal use included | Offering it "in a commercial product or service" that substitutes for it. **Inference:** a free rename is arguably not barred | No. Each version becomes Apache-2.0 after two years | https://raw.githubusercontent.com/getsentry/fsl.software/main/FSL-1.1-ALv2.template.md |
| **Fair Core License** | FSL "with additional limitations derived from the ELv2": any use "that does not compete with the business interests of the author" | Competing use; unlocking key-gated features | Only key-gated features. Each version converts to Apache-2.0 or MIT after two years. Used by Keygen | https://fcl.dev/ (licence text itself not read) |
| **Elastic License 2.0** | Use, copy, distribute, modify | Managed-service hosting; circumventing "the license key functionality"; removing notices | Only key-gated features | https://www.elastic.co/licensing/elastic-license |
| **PolyForm Small Business** | All use by companies under "100 total individuals" and "1,000,000 USD (2019)"; changes and distribution | Use by a larger company | Only above the threshold | https://polyformproject.org/licenses/small-business/1.0.0 |
| **PolyForm Internal Use** | "the internal business operations of you and your company"; changes | Distribution | No | https://polyformproject.org/licenses/internal-use/1.0.0 |
| **PolyForm Noncommercial** | Personal, research, noncommercial organisations; distribution | Any business use | Yes, a solo developer at work included | https://polyformproject.org/licenses/noncommercial/1.0.0 |
| **SSPL** | Running it "without conditions"; GPL-style redistribution | Offering it "as a service" without releasing all "Service Source Code" | No | https://www.mongodb.com/legal/licensing/server-side-public-license |
| **Sustainable Use** (n8n) | Use "only for your own internal business purposes or for non-commercial or personal use" | Commercial provision. **Inference:** distribution is only "free of charge for non-commercial purposes", so copies handed to companies are arguably outside it | No; n8n charges through `.ee.` files | https://raw.githubusercontent.com/n8n-io/n8n/master/LICENSE.md |
| **EE licence** (Langfuse `ee/`, PTL's choice) | Copy and modify "for development and testing purposes"; publish patches | Production use without a subscription; any distribution | Yes, for its folder | https://raw.githubusercontent.com/langfuse/langfuse/main/ee/LICENSE |
| **Commercial with source** (Sidekiq) | Licensees get and modify source (§2) | Any distribution or sublicence (§3.1(b)) | Yes | https://raw.githubusercontent.com/sidekiq/sidekiq/main/COMM-LICENSE.txt |

**What this sorts into (Inference):**
- **Can make company use paid:** BSL 1.1 (with a grant for individuals only), PolyForm Noncommercial, PolyForm Small Business above its threshold, an EE licence, a commercial licence. These are the only forms for the framing's "everything open source, with teams bound by a licence that requires payment". None is OSI open source, so the option is really "source-available".
- **Cannot:** FSL, ELv2 and FCL (outside key-gated code), PolyForm Internal Use, SSPL, Sustainable Use. They stop competitors and hosts, not teams, and with no hosting (PTL → `## Decision`) that is mostly not the threat at hand. FCL's key-gating fits the team-module case best of these, but it converts after two years, which is PTL's own objection under **Rejected: FSL.**
- **A PTL lead does not hold.** PTL → `### Enforcement without hosting` item 1 proposes a licence "modelled on the Sustainable Use License or FSL" that "requires a key for team use". Neither text charges internal team use; only an EE or commercial form does.
- **PolyForm fits poorly at both ends.** Small Business leaves every company under 100 people free, likely most DevScene adopters (no adopter-size data exists). Noncommercial charges the solo developer at work too, which cuts the showcase. This supplies the reason PTL omitted for **Rejected: PolyForm.** (PTL → `### How option A sits in the repository`).

### 2.2 What enforcement rests on in practice

| Lever | What it really does | Source |
|---|---|---|
| **Copyright suit** | Licence conditions are enforceable as copyright conditions in the US (Jacobsen v. Katzer, 2008, per a law-firm summary). Elastic's 2019 suit against floragunn over copied proprietary code settled in 2022. | https://www.goodwinlaw.com/en/insights/publications/2010/01/jacobsen-v-katzer-open-source-licensor-prevails-on-summary-judgment-motions (secondary); https://ir.elastic.co/news/news-details/2022/floragunn-GmbH-Amazon-and-Elastic-Issue-Joint-Statement-Regarding-Settlement-of-Search-Guard-Litigation (Documented, a party's statement) |
| **US statutory damages** | Barred for infringement begun before registration, unless registered within three months of publication. Otherwise actual damages must be proved. | https://www.law.cornell.edu/uscode/text/17/412 (Documented) |
| **DMCA takedown** | GitHub removes content on notice, but each fork must be named, and a counter-notice restores it unless suit is filed within 10–14 days. | https://docs.github.com/en/site-policy/content-removal-policies/dmca-takedown-policy (Documented) |
| **Trademark** | The only lever that also reaches Apache forks. npm handles name claims under GitHub's trademark policy. Neo4j v. PureThink turned largely on trademark. An EU mark costs €850 for one class online. | https://docs.npmjs.com/policies/disputes (Documented); https://www.theregister.com/2022/04/02/court_neo4j_ruling/ (secondary); https://www.patentamt.at/en/trademarks/apply-for-trademarks/international-trademark/eu-trademark (Unverified: a national office's page, not the EUIPO's) |
| **Key check** | Removable by anyone with the source; ELv2, FCL and EE licences make removal a breach. Whether it is also an anti-circumvention offence is untested. | ELv2 text (Documented); **Lawyer** |
| **Audit and phone-home** | Sidekiq sends "aggregate usage data", forbids blocking it and may ask an annual attestation (§11.2); Enterprise "does phone home daily". The strongest lever found; it contradicts PTL's no-phone-home rule. | COMM-LICENSE §11.2; https://github.com/sidekiq/sidekiq/wiki/Commercial-FAQ (Documented) |
| **Loss of updates and support** | A lapsed Sidekiq customer loses "access to the gem server and priority support". | Sidekiq FAQ (Documented) |
| **Buyer self-policing** | Companies with licence scanners and procurement rules pay to stay compliant. | PTL → `### F4` (Inference there, not re-checked) |

**Blunt reading (Inference).** Against a renamed free copy, a solo maintainer's licence is mostly theoretical as a legal weapon. DMCA notices clear public forks until a counter-notice forces suit. Private use inside one company, the framing's "their own company" case, is invisible without phone-home. Damages are thin and litigation costs dwarf them; Elastic was a funded company suing a competing vendor. What enforces is the buyer's compliance, the name and the next version. So "licence-required payment" works only on companies that would pay once asked, and stops neither a determined renamer nor a company running an old Apache release.

**PyPI catch (Documented).** Under PyPI's Terms of Service (effective 2025-02-25), content not under an "Included License" is granted to "the PSF, its legal successors and assigns, and all other users of the Service" under "an irrevocable, worldwide, royalty-free, nonexclusive license to reproduce, distribute, transmit, display, perform, and publish the Content". The licences "will end when you remove Your Content from our servers", and the grant gives the PSF no right to sell it (https://policies.python.org/pypi.org/Terms-of-Service/). **Inference:** a paid Python package must never go to public PyPI. Removal ends the grant from then on, but every user who downloaded it before removal received it.

---

## 3. Option B: private delivery, source open to paying teams

### 3.1 Licence form

The Sidekiq model is a commercial EULA, not a public licence (COMM-LICENSE, Documented): a non-transferable licence with no sublicence (§1.1), source for modifications (§2), no distribution or appliance bundling (§3.1(b), (d)), usage reporting (§11.2), destroy copies on termination (§7.2), Oregon law (§13.6). What a customer may do: read, build and modify the source for its own use, but not pass on the code or credentials, as #497's lead asks. **Lawyer:** an EU maintainer needs a usable governing law and forum, and a check on the EU Software Directive's user rights a contract cannot exclude (not checked here).

### 3.2 Delivery mechanics and the maintainer's effort

| Need | Cheapest route found | Source | Note |
|---|---|---|---|
| Payment, VAT, invoice | A merchant of record | PTL → `### Enforcement without hosting` | Not re-checked |
| Code access | Polar's GitHub benefit "invites customers as collaborators on a private repository", Read by default, and "removes the customer as a collaborator" when the benefit is revoked | https://polar.sh/docs/features/benefits/github-access (Documented) | Earlier clones stay usable (Inference); Read may "Send pull requests from forks" (https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization) |
| npm artefact | GitHub Packages hosts npm | https://docs.github.com/en/packages/learn-github-packages/introduction-to-github-packages (Documented) | Per-customer tokens to manage |
| Python artefact | GitHub Packages does not list Python | same (Documented) | A third-party index, or git-URL installs (Inference) |
| Licence key | Polar keys "validate against Polar's API"; no offline mode is described | https://polar.sh/docs/features/benefits/license-keys (Documented) | Phone-home via a third party; PTL's offline signed key must be self-built |

**Inference, effort against option A:**
- **Two release trains:** a CI compatibility matrix of the private package against every supported free version, where A releases one repository.
- **Access administration:** Polar automates invites; leaked credentials still need Sidekiq's warn, rotate, lock process.
- **Trials:** a trial invite or key, and documentation good enough to buy from.
- **A private Python index the maintainer runs** is a service at the edge of the no-hosting decision; git-URL installs avoid it.

### 3.3 Trust and evaluation

| | A. Public EE folder | B. Private, source to licensees |
|---|---|---|
| Can a buyer audit before paying? | Yes | No; only after purchase or under a trial |
| Visible to the public as a showcase | Yes, all of it | No; only the free parts |
| Effort to copy without paying | `git clone`, then breach the licence | Pay once, or obtain leaked credentials, then breach the contract |
| Fits an unknown solo vendor | Better: the code is the credential | Worse: buyers must trust before seeing (Inference) |

**Inference:** B moves the barrier from "read the licence" to "pay to see", stopping casual free-riders at the cost of the showcase and evaluation path. PTL's "Move to B only if real leakage appears" (`## Delivery options`) still holds.

---

## 4. The closed-bridge constraints, each answered

### 4.1 DevScene's free flows depend on `devscene-flow-host`

**Documented:** the host declares `devscene-flow-walker` and `devscene-planning-driver` (`devscene-flow-host/pyproject.toml:11-12`), run by `scripts/flow-walker.sh:249` and `scripts/autonomous-watcher.sh:189-199`, and runs a headless `claude` session per node (`devscene-flow-host/src/devscene_flow_host/host/claude_executor.py:1-2`).

**Answer:** the host is the free product's engine and cannot be closed. A paid bridge needs a split: a **free host** (Apache-2.0: walker, planning driver, executor, stores; mostly Apache already, §1), and a **paid bridge**, a separate package holding only new code linking the host to RagScene, a TraceScene, combined run analytics and #494's run summary. The free host must be complete on its own, or every flow is maintained twice. This depends on fork 02's module map.

### 4.2 The one-way dependency rule

**Answer** (to PTL → `### How option A sits in the repository`, **One-way dependency.**): the split satisfies it if the bridge registers through Python entry points (https://packaging.python.org/en/latest/specifications/entry-points/) and the host only looks it up. An import-linter contract that `devscene_flow_host` never imports the bridge extends the existing ones (`graphscene/pyproject.toml:54`, `devscene-flow-host/pyproject.toml:56-66`) (Inference).

**Cost (Inference):** each link point is a stable, public Apache seam. Anyone may write a free bridge against it; the paid one is protected only by being first and better.

### 4.3 The flow host's code is already Apache-2.0

**Answer:** closing it is not possible; only new code can be closed, in a new package or folder under a new licence. Consequences (Inference): whatever a bridge reuses from today's host stays free to fork, so a rival free bridge starts from the same base. #425's rule ("anything useful without DevScene moves into GraphScene first") moves still more code to the Apache side, so fork 02's list fixes how much could ever be closed. Not being on npm changes nothing legally: the grant attaches to the public repository, not to a registry release.

### 4.4 Studio fully open source for SignPath

**Documented:** PTL → `### How option A sits in the repository`, **Studio offers the team features but contains no EE code.** SignPath's terms (https://signpath.org/terms) are silent on an app that calls a separate proprietary program it does not ship.

**Answer:** the PTL pattern holds: Apache screens calling `devscene … --json` verbs, the bridge outside Studio's package. Risks (Inference): Studio's code must never also be commercially licensed ("without commercial dual-licensing"), and PTL's open question 2 (ask SignPath) now covers bridge screens too.

### 4.5 No hosted products (PTL → `## Decision`, item 1)

**Answer:** a bridge on the customer's machines and Actions is clear of it. Edges to watch (Inference): a private package index the maintainer runs (§3.2), Polar's online key check (phone-home, which PTL ruled out), and a database run for a customer (§5).

### 4.6 Anthropic's terms

**Documented, current on 2026-11-29** (https://code.claude.com/docs/en/legal-and-compliance):
- "preinstalling or running Claude Code in your products or services … requires agreeing to our Commercial Terms": the binary "must not be modified", no login method removed, and "Customers may not pay for, resell, or intermediate Claude usage". End users may still sign in "to the unmodified Claude Code binary with their own Claude subscription".
- New relative to PTL F2: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK."
- Agent SDK developers "should use API key authentication" and may not route requests through plan credentials "on behalf of their users".

**Also Documented:** the Agent SDK is under the Commercial Terms "including when you use it to power products and services that you make available to your own customers" (https://code.claude.com/docs/en/agent-sdk/overview). The Commercial Terms (2025-06-17) bar unapproved resale (https://www.anthropic.com/legal/commercial-terms); the Consumer Terms (2025-10-08) bar automated access except by API key or explicit permission (https://www.anthropic.com/legal/consumer-terms). PTL F2's billing conflict is settled: the help centre confirms the 2026-06-15 change was paused, and its 2026-10-07 update says Agent SDK and `claude -p` "still draw from your subscription limits". The same update adds monthly API credits to Max, Ultra and Team plans for keys from a linked Console organisation (https://support.claude.com/en/articles/15036540).

**Answer:** a paid bridge that never touches credentials or bills Claude stays outside the money-path rules, as PTL F2 and Studio 09 F7 concluded (`firu-daniel/devscenestudio`, `research/product-startup-research/09-anthropic-terms-licensing.md` → `### F7. Monetisation (Q6)`; PTL's `docs/…` path no longer matches). Two points sharpen it (Inference). A paid package that launches the `claude` binary is plausibly "running Claude Code in your products", so it must run the binary unmodified with every login method intact; `claude_executor.py` already launches the published binary. And team-scale unattended runs on members' Pro or Max logins strain "ordinary, individual usage", so a paid tier should document API keys or cloud credentials as its supported route; the new plan API credits make that route cheaper for members. That usage point is PTL → `## Open questions` item 1 (subscription tokens shared by a team). **New in this fork, Lawyer or Anthropic:** whether the maintainer must itself accept the Commercial Terms to sell such a package; "your products or services" reads as yes.

---

## 5. A customer-run PostgreSQL for GraphScene and RagScene

### 5.1 Does it stay clear of the hosting risks?

| Risk | Maintainer runs the DB | Customer runs the DB |
|---|---|---|
| Holding customer data (prompts, reports, indexed docs) | Yes: GDPR processor duties at minimum | No: the maintainer never sees it, and a vendor whose tool runs on the customer's systems is not by that alone a processor (Unverified: EDPB Guidelines 07/2020 per https://www.mayerbrown.com/en/insights/publications/2020/09/european-data-protection-board-publishes-guidelines-on-the-concepts-of-controller-joint-controller-and-processor) |
| Breach or intrusion of the server | The maintainer's | The customer's, like their GitHub and Actions today |
| Corrupted data from a code bug (migration, lock, write) | The maintainer's, operationally and legally | Still traceable to the maintainer's code, but on the customer's system, under the licence's warranty disclaimer |

**Answer:** the working assumption holds for PTL → `## Decision`'s first two risks; a maintainer-run database does not. The third becomes ordinary software liability, as for a corrupted `FileStateStore` file today, with changes once code is paid (Inference, **Lawyer**):
- **Warranty.** Apache-2.0 §7–8 disclaim it; a paid contract usually carries some.
- **The revised EU Product Liability Directive** counts "destruction or corruption of data that are not used for professional purposes" as damage, exempts "free and open-source software that is developed or supplied outside the course of a commercial activity", and applies to products placed on the market after 2026-12-08 (Directive (EU) 2024/2853, Art. 6(1)(c), 2(2), 2(1), via the mirror https://lawplayer.com/eu/act/32024L2853; Unverified against EUR-Lex, which returned an empty page). Team data is mostly professional, but a paid package loses the exemption.
- **The EU Cyber Resilience Act** reaches free software only when "made available on the market"; software "not monetised by their manufacturers" is not a commercial activity (https://digital-strategy.ec.europa.eu/en/policies/cra-open-source, Documented). Reporting duties began 2026-09-11 (https://www.goodwinlaw.com/en/insights/publications/2026/09/alerts-lifesciences-technology-preparing-for-eu-cyber-resilience-act; Unverified, secondary). **Unverified** (a mirror of Recital 15 with a gap, https://prighter.com/resources/laws/cyber-resilience-act/recitals/recital-15): "charging a price for technical support services" and "accepting donations exceeding the costs" can make supply commercial; donations "without the intention of making a profit" do not. A vendor summary reads optional paid support as "typically" not commercial (https://www.greenbone.net/en/blog/cra-open-source-software/, secondary), so sources disagree. **Inference:** the question is not unique to paid code. It may reach PTL's option C (paid support and setup) and above-cost sponsorship too; only below-cost donations are clearly outside. The PLD exemption uses the same "commercial activity" words. Fork 05 should weigh CRA and PLD cost against every monetised option.

### 5.2 What a Postgres store adds to the packages' own load

**What exists (Documented):** GraphScene's `StateStore` asks for `read`, an atomic `write` and a `lock` "exclusive across processes and threads" (`graphscene/src/graphscene/model/walk_state.py:68-82`). Its only adapter, `FileStateStore`, uses `fcntl` (`graphscene/src/graphscene/adapters/state_file.py:20,33`), as does the flow host's refusals store (`devscene-flow-host/src/devscene_flow_host/host/refusals.py:25`). RagScene's predecessor already depends on `psycopg[binary]>=3.2` (`docs-retrieval-service/pyproject.toml:11`).

**What a remote store adds (Inference except where cited):**

| Area | Load | Where already answered |
|---|---|---|
| **Locking** | `lock` maps to an advisory lock. Session-level locks "do not honor transaction semantics" and last until released or the session ends (https://www.postgresql.org/docs/18/explicit-locking.html, Documented). A walk lock held across a long agent session needs one, which breaks behind a transaction-mode pooler; a dropped connection is a lost lock. | Not in RagScene 03: new for GraphScene |
| **Migrations** | A versioned, forward-only schema for walk state and passage records, applied by an admin step, not on open | 03 → `### What today's store asks of a Postgres` (extensions belong to an admin step) |
| **Supported versions** | Majors are supported "for 5 years"; 15–19 today, 15 ending 2027-11-11 (https://www.postgresql.org/support/versioning/, Documented). CI on the oldest and newest; `pg_textsearch` needs PG 17/18 | 03 → `## 1. Store and database` |
| **Two stores to keep equal** | File and Postgres adapters must pass the same contract suite, Windows included | PTL → `### What would need to change` item 5 |

TLS, credentials, least-privilege roles, pooling and tenancy apply to GraphScene's store exactly as `docs/rag-extraction-research/03-sources-database-security.md` → `## 2. Database connection security` sets them out for RagScene's.

**Answer:** the load is real but bounded: RagScene 03 already designs most of it, and GraphScene's new parts are lock semantics and migrations. PTL made the adapter free (PTL → `## Each idea, assessed`, "Dropped as paid"); nothing here changes that, and its security duties apply whatever its licence.

---

## Open questions

1. **Lawyer:** the EE or commercial licence text: a governing law and forum usable by an EU sole trader, and the EU Software Directive's user rights.
2. **Lawyer:** whether removing a key check is also an anti-circumvention offence, in the EU and the US.
3. **Lawyer:** CRA and Product Liability Directive status of each monetised route, not only a paid add-on: paid support and setup (option C), sponsorship income above costs, and a paid package. Also whether a paid add-on pulls the free core it extends into scope.
4. **Lawyer or Anthropic:** whether selling a package that launches the customer's `claude` binary needs the maintainer's own acceptance of the Commercial Terms (new here), and whether team-scale unattended use on Pro or Max logins is "ordinary, individual usage" (PTL → `## Open questions` item 1).
5. **SignPath:** whether Studio stays eligible when its screens call an unbundled proprietary CLI module.
6. **Maintainer:** register "DevScene" (and "GraphScene") as marks before any paid offer. The mark is the only lever that also binds Apache forks.
7. **Maintainer:** whether to register US copyright within three months of each paid release, the only route to US statutory damages.
8. **Hands-on:** a Postgres `StateStore` spike: advisory-lock behaviour across a dropped connection and behind PgBouncer, against PG 15 and 18.
9. **Fork 02:** how much of the flow host is generic, which bounds any closable bridge.

## Fork verdict

Licences can make company use of new code unlawful without payment: an EE licence, a commercial licence with source, BSL with a narrow grant, PolyForm Noncommercial, or PolyForm Small Business for large companies only. FSL, Elastic, the Fair Core License (outside key-gated code), PolyForm Internal Use, SSPL and Sustainable Use cannot: they stop hosts and competitors, not teams, so PTL's lead of a key licence "modelled on the Sustainable Use License or FSL" does not hold. None reaches what is already public: GraphScene, the flow host and 0.7.x stay Apache-2.0, forkable under any name but "DevScene". Enforcement against a renamed free copy is weak for a solo maintainer; what enforces is the trademark, the buyer's compliance and the next version. A closed bridge is workable only as new code in a separate package over a complete free host, whose seam lets anyone write a rival bridge. Option B stops casual free-riding better than A but costs trust, evaluation and the showcase, so it waits for evidence of leakage, as PTL said. A customer-run Postgres keeps clear of the hosting risks; its security load falls on the packages either way. Confidence: high on licence texts and Anthropic's terms; medium on enforcement in practice (no key-circumvention case found); low on the CRA and PLD effect, which may reach paid support and above-cost sponsorship too, and needs a lawyer.

## Review response

Every claim in the review was re-checked on 2026-11-29 before it was applied.

| Finding | Status |
|---|---|
| Must 1, commit count | Applied: `git rev-list --count 39db386a` gives 300. The 301 came from the research branch's HEAD. |
| Must 2, PyPI terms | Applied: now cites the current Terms of Service (2025-02-25), with the grant ending on removal and no right to sell. The Lawyer caveat is dropped. |
| Must 3, PTL open question 1 | Applied: the pointer now sits on the usage point, and the Commercial Terms question is marked new here (PTL line 312 checked). |
| Should 1, length | Applied: all listed cuts, plus more (licence table, Anthropic list, 5.1). About 4,200 words, URLs included. |
| Should 2, PTL's Sustainable Use / FSL lead | Applied, in §2.1 and the verdict. |
| Should 3, FSL inference label | Applied. |
| Should 4, CRA applied evenly | Applied, with a caveat. A mirror of Recital 15 supports the review on paid support and above-cost donations. A vendor summary reads optional paid support as "typically" not commercial, so both are cited and the point is marked Unverified. Open question 3 now covers option C and sponsorship. |
| Should 5, Fair Core License | Applied as a row (from fcl.dev; the licence text itself was not read). It sorts with FSL and ELv2. |
| Should 6, pull requests on Read | Applied: GitHub's roles page says Read may "Send pull requests from forks". |
| Should 7, Studio 09 path | Applied: the file is at `research/product-startup-research/09-anthropic-terms-licensing.md`, where `### F7` was confirmed. |
| Nice 1, API credits | Applied in §4.6. |
| Nice 2, EUIPO fee | Not applied: the EUIPO fee pages returned 403. The figure stays Unverified. |
| Nice 3, Sustainable Use distribution | Applied as an Inference in the row. |
| Nice 4, split open question 6 | Applied (now items 6 and 7). |
