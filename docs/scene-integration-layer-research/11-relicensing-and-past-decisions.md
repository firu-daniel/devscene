# Scene integration layer research — Relicensing, and the earlier decisions re-examined

**Who reads this:** the maintainer weighing a licence change under R3.4, and the synthesis author. **It owns:** what changing the licence, rewriting or deleting history, making the repository private, or starting a new repository does and does not achieve; who holds the rights to relicense; which licence fits each route forks 06–10 weigh; the three earlier documents re-examined claim by claim (R3.3). **It does not own:** the licence table and enforcement levers (`04 → §2`), the large relicensings' revenue (`03 → §2`), whether hosting, services, acquisition or demand hold up (forks 07–10).

Short names: **PTL** is `docs/paid-team-layer-research.md`; **Port** is `docs/second-runtime-port-decision.md`; **Walker** is `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`; **Synthesis R2** is `docs/scene-integration-layer-research/README.md` as written after round 2 (round 3 rewrites it).

**This is not legal advice.** Points marked **Lawyer** need a lawyer before any licence change, history rewrite, contract or sale.

## How this was researched

A supervised session on 2026-11-29; every web source was retrieved that day. Route: primary texts (Apache-2.0, AGPL-3.0, GitHub and npm policy pages, Anthropic's terms, the US Copyright Office, the US Supreme Court docket); vendor announcements and docs for precedents; registry and GitHub APIs (`npm view`, `npm pack`, `gh api`, `gh pr diff`, the Software Heritage, npmmirror and Wayback APIs); this repository at `origin/dev` = `39db386a`.

Three kinds of statement, as in PTL → `## How this was researched`: **Documented** (a source states it: URL, command, or `path:line` / `path → ## heading`), **Inference** (this fork's conclusion), **Unverified** (only secondary sources, or sources disagree). Each re-examined decision is also sorted as a **finding** (evidence-backed), a **constraint** (an external rule) or a **preference** (the maintainer's choice).

Searched without result: an archived copy of this repository; any merged outside contribution; any ruling on relabelling published open-source history.

---

## 1. What has been given, and to whom

| Item | Fact | Source |
|---|---|---|
| Repository | Public, created 2026-09-09, Apache-2.0, 2 stars (one the maintainer's own, 2026-11-05), 2 forks | `gh repo view`; `gh api …/stargazers` (Documented) |
| When it became public | By 2026-09-10: a non-collaborator starred it at 08:58 UTC that day (Inference; collaborators are the maintainer alone). Exact date Unverified | `gh api …/stargazers`, `…/collaborators` (Documented) |
| Forks | `XRafik/autonomous-sdlc-harness` (created 2026-10-28; holds `dev` to 2026-10-28) and `mikemikimike/autonomous-sdlc-harness` (created 2026-11-04; `main` to 2026-10-11, one own commit on a side branch) | `gh api repos/<fork>/commits`, `/branches` (Documented) |
| What the forks lack | Both predate `graphscene/` (first commit 2026-11-19) and `devscene-flow-host/` (2026-11-23) | `04 → §1` (Documented) |
| Clones | 12,794 clones by 2,218 unique cloners in 14 days | `gh api …/traffic/clones` (Documented). **Inference:** most are automated (Actions checkouts, run copies, bots); copies exist that no one can list |
| npm | `0.0.0-stage`, `0.7.0`, `0.7.1`, all 2026-11-13, all `Apache-2.0`; one maintainer; 29 downloads in the week to 2026-11-28; no dependents found | `npm view devscene`; `api.npmjs.org/downloads`; registry search (Documented) |
| What `0.7.1` contains | 245 files: compiled `dist/` JS (source maps with no `sourcesContent`), `templates/`, `scripts/`, `LICENSE`, `NOTICE`; no `.ts`, no `plugin/`, no Python | `npm pack devscene@0.7.1` (Documented) |
| Mirrors and archives | npmmirror serves all three versions; no Software Heritage origin (API 404) and no Wayback snapshot | the APIs (Documented) |
| Next release | The npm package will carry `graphscene/` and `devscene-flow-host/` under `dist/python/` (`cli/package.json:14` stages the flow host) | Documented |

**Authorship.** At `origin/dev` = `39db386a`, all 300 commits name the maintainer as author; 292 were squash-merged through GitHub's web interface, so GitHub is their committer (no merge commits: `git log --merges` → 0). The research branch tip adds 8 more by the maintainer (308, the count fork 09 uses). No commit carries a `Co-Authored-By` trailer. All Documented by `git log`.

**Outside pull requests.** #208 (XRafik) and #256 (mikemikimike) were closed unmerged, with "#200 done with #211" and "Done with #323" (Documented). Comparing added lines over 25 characters, 14 of #208's 123 recur in #211 and 9 of #256's 260 in #323; every shared line is an import, a common idiom or an existing test helper's call, such as `import test from 'node:test';` or `const root = ctx.repoRoot;` (`gh pr diff`, Documented). #211 merged 2026-10-29 13:25, four minutes before #208 closed; #323 merged one minute before #256 closed (Documented). **Inference:** the features were implemented independently, with no verbatim reuse beyond idioms. Ideas and approach are not protected by copyright.

**So the maintainer is the only human contributor** to merged code. Whether that means the maintainer holds copyright in all of it is §2.2's question.

---

## 2. What each relicensing route actually achieves

### 2.1 The legal base

- **The grant is irrevocable.** Apache-2.0 §2: a "perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license"; the only termination is §3's, of the patent licence (https://www.apache.org/licenses/LICENSE-2.0, Documented; `04 → §1`). §1's "Source or Object form" brings npm's compiled `dist/` under it too.
- **Other terms for derivatives are allowed.** §4's last paragraph: a licensee "may provide additional or different license terms and conditions … for any such Derivative Works as a whole", provided the Work's own conditions are kept (Documented). **Inference:** Apache-licensed code, the maintainer's or a contributor's, may sit inside a later EE, BSL or commercial version, so long as its notices are carried. Unlike GPL code, it does not block relicensing the combined work (**Lawyer** to confirm for any reused contribution).
- **Contributions arrive under Apache twice over.** Apache §5 (Documented; `CONTRIBUTING.md:9`), and GitHub's Terms §D.6: "Whenever you add Content to a repository containing notice of a license, you license that Content under the same terms", unless a separate agreement such as a CLA says otherwise (https://docs.github.com/en/site-policy/github-terms/github-terms-of-service, Documented).

**Inference:** with no third party's rights involved, the maintainer may relicense every future version freely. No rewrite, deletion or new repository is needed for that, and none of them reaches any copy already received.

### 2.2 AI-generated code and ownership

The repository is developed "with the harness itself" (`CONTRIBUTING.md:5`, Documented): much of its code was written by Claude agents in harness runs, under the maintainer's plans and reviews. That is an Inference from the self-adoption; git metadata does not show it (§1).

- **US.** The Copyright Office's Part 2 report (2025-01-29) protects AI-assisted work where "a human-authored work is perceptible in an AI output" or "a human makes creative arrangements or modifications of the output", "but not the mere provision of prompts" (https://copyright.gov/newsnet/2025/1060.html, Documented).
  - Thaler v. Perlmutter (D.C. Cir., 2025-03-18) requires human authorship (wording from summaries, Unverified); certiorari was denied on 2026-03-02 (No. 25-449, https://www.supremecourt.gov/docket/docketfiles/html/public/25-449.html, Documented). Final for wholly machine-made work; AI-assisted work stays undecided.
- **EU.** The CJEU's test is the "author's own intellectual creation". A JURI study (July 2025) reportedly finds fully AI-generated output below it by default (https://www.jonesday.com/en/insights/2025/08/european-parliaments-new-study-on-generative-ai-and-copyright-calls-for-overhaul-of-optout-regime; Unverified, secondary).
  - On 2026-03-10 Parliament adopted the Voss resolution on copyright and generative AI, 2025/2058(INI), 460–71–88 (https://howtheyvote.eu/votes/186169, Documented). It is non-legislative, with no "immediate legal consequences" (https://communia-association.org/2026/03/10/parliament-adopts-ini-report-on-ai-and-copyright-no-clear-path-forward/, secondary); its text on AI-generated works was not read (Unverified). National law was not checked (**Lawyer**, OQ2).
- **Anthropic.** Which terms apply depends on how the code was written. On a Pro or Max login the Consumer Terms (2025-10-08) apply: "we assign to you all our right, title, and interest (if any) in Outputs". Through API keys the Commercial Terms (2025-06-17) apply: Customer "owns its Outputs" (https://www.anthropic.com/legal/consumer-terms, https://www.anthropic.com/legal/commercial-terms, Documented). Both assign only what rights exist.

**Inference:**
- No other person owns the code; the open question is how much of it is protected at all.
- That weakens restrictive licences, not Apache: a licence restricts only what copyright protects. The likeliest protected parts are the plans, prompts, contracts, and the corpus's selection and arrangement. An acquirer's diligence will ask (fork 09).

### 2.3 Each route

| Route | Legal effect | Practical effect | Cost |
|---|---|---|---|
| **Licence future commits differently** (an EE folder, a relicensed core) | New code takes the new licence; every Apache copy received stays Apache (§2.1) | Forks start from the last Apache commit, as OpenTofu, Valkey and OpenSearch did (`03 → §2.1`) | A licence text (**Lawyer**); per-package metadata (`04 → §1`) |
| **Rewrite history** (`git filter-repo`, force-push) | None: the grant attaches to copies distributed (Inference). Relabelling past commits as never Apache may misrepresent their terms (**Lawyer**) | Data stays reachable "in any forks", "via their SHA-1 hashes in cached views" and "through any pull requests that reference them", and "You cannot remove sensitive data from other users' clones" (https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository, Documented). Every clone, fork and run copy breaks (Inference) | Breaks the maintainer's own worktrees and run copies |
| **Make the repository private** | None for grants made | Public forks "stay public in a separate network" (https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/what-happens-to-forks-when-a-repository-is-deleted-or-changes-visibility, Documented). Neither holds GraphScene or the flow host (§1); unknown clones may (Inference) | Showcase, stars, issues, the published `main` |
| **Delete the repository** | None for grants made | "Deleting a public repository will not delete any forks"; restorable "within 90 days" (https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository, Documented); "An active public fork becomes the new upstream" (fork page above). Every `#NNN` reference in the tree dangles (Inference) | As above, plus the issue history |
| **New repository** (same code, or a clean-room rewrite) | Same as licensing future commits; a rewrite escapes no third party's code, since none is merged (§1) (Inference) | The old history survives in forks and clones; the Apache version stays a free competitor | A re-seed, or months for a rewrite |
| **Unpublish from npm** | None for copies downloaded | Allowed after 72 hours only with no dependents, "less than 300 downloads over the last week" and "a single owner/maintainer"; "Once `package@version` has been used, you can never use it again" (https://docs.npmjs.com/policies/unpublish, Documented). `devscene` meets all three (§1). npmmirror keeps copies; whether it drops them is Unverified | Breaks `npx devscene init` pinned to 0.7.x; deprecation is the documented alternative |
| **Archives** | None for grants | Public repositories are "included in the GitHub Archive Program" by default, with partners including "Software Heritage Foundation and Internet Archive"; opting out is possible (https://docs.github.com/en/repositories/archiving-a-github-repository/about-archiving-content-and-data-on-github, Documented). No copy found yet (§1). Software Heritage's removal process is Unverified: its content-policy page returned access denied, and only a search summary of its mirror takedown page was seen | Opting out is free |

**Inference, on what "starting from scratch" buys:**
- Legally nothing; practically a thinner footprint for `dev`'s Apache GraphScene and flow host, which any unknown holder may still publish. It costs the stars, issues and history buyers, sponsors and clients read (forks 08, 09).
- One window matters: those packages are in no npm release yet (§1). The next release multiplies copies through registries and mirrors, so a licence change for their future versions is cheapest before it.

### 2.4 Precedents not in fork 03

HashiCorp, Elastic, Redis and the .NET libraries are in `03 → §2.1`–`§2.2`: each changed future releases only, and each fork started from the last open release.

| Project | Change | Source |
|---|---|---|
| Sentry | BSD-3 to BSL about 2019, then FSL on 2023-11-17, each version converting to "Apache 2.0 or MIT" after two years | https://blog.sentry.io/introducing-the-functional-source-license-freedom-without-free-riding/ (Documented) |
| CockroachDB | 2024-08-15: "retiring our Core offering"; one Enterprise licence, free under $10M annual revenue, also covering "new patch releases of versions 23.1 and later". Enterprise Free clusters "will be throttled after 7 days without sending telemetry" | https://www.cockroachlabs.com/blog/enterprise-license-announcement/; https://docs.cockroachlabs.com/docs/stable/licensing-faqs (Documented) |

**Inference:** no precedent rewrote history. CockroachDB shows the one lever an owner keeps over old lines (new fixes under the new licence) and telemetry as enforcement in a free self-run tier.

---

## 3. Which licence fits each route

| Route (fork) | Fits | Why | Against |
|---|---|---|---|
| **Open core, paid tier run by the customer** (05, 06) | Apache core plus an EE folder, or a Sidekiq-style commercial licence for a private package | Only these charge internal team use (`04 → §2.1`) | Source-available; patchable key (`04 → §2.2`); weaker over agent-written code (§2.2) |
| **Agent builder** (R3.2, 06) | As open core, if a paid part exists; otherwise Apache | **Inference:** an agent builder raises no licence question of its own | — |
| **Hosted service** (07) | Server code unpublished; the open client stays Apache | **Inference:** a service needs no source licence. AGPL, SSPL, ELv2 and FSL exist to stop *others* hosting open code | AGPL §13 only makes a modified hosted version offer its source (https://www.gnu.org/licenses/agpl-3.0.txt, Documented); ELv2 bars managed hosting (`04 → §2.1`). No hosting competitor exists today (Inference) |
| **Services only** (08) | Apache, unchanged | Widest adoption; no change cost (Inference) | Only time to sell (`05 → §3`) |
| **Licence-required payment** (05 outcome 10) | BSL 1.1 with an individual grant, PolyForm Noncommercial or Small Business, or commercial | `04 → §2.1` | Not OSI; Apache versions forkable (`04 → §2.2`) |
| **Acquisition** (09) | Apache with clean ownership, or any licence the owner can change | **Inference:** a buyer acquires the right to choose future licences, which needs one owner and no unlicensed inbound code. IBM bought HashiCorp with its MPL releases still forkable (`03 → §2.1`) | "Code licensed under the GNU Affero General Public License (AGPL) MUST NOT be used at Google" (https://opensource.google/documentation/reference/using/agpl-policy, Documented); agent-written code is a diligence item (§2.2) |
| **All free, sponsorship** (05 outcome 11) | Apache, unchanged | No change cost | Yield (`03 → §3`) |

**Inference:** only open core and licence-required payment need a licence change, and neither needs history rewritten. Hosting needs no change to the open code. Services, sponsorship and acquisition are best served by keeping Apache and clean ownership, with a CLA before the first merged outside contribution.

---

## 4. The earlier documents, claim by claim

Kind: **F** finding, **C** constraint, **P** preference. Status is one of **Holds**, **Open** (live, to be settled by named evidence), **Narrowed**, **Falls** or **Superseded** (replaced by a later choice, not shown wrong).

### 4.1 `docs/paid-team-layer-research.md`

| Claim | Kind | Status | What would reverse it |
|---|---|---|---|
| **No hosted products** (`## Decision` 1) | **P**, an uncosted risk judgment | **Open** (R3.3). Elastic Cloud is nearly half (46%) of Elastic's revenue (`03 → §2.1`); LangChain earns from hosted LangSmith (PTL F1). **Inference:** for large vendors hosting is the main documented earner. Whether that carries over to a solo maintainer is fork 07's to show | Fork 07: a hosted offering a solo EU maintainer can run within GDPR, security and Anthropic's terms, which comparable customers pay for |
| **Only paid line: team and governance** (Decision 2) | **P** on F3 / F4 | **Open**: one candidate among several (`05 → §2`) | Fork 06's or 07's line earning more on evidence |
| **Suite stays free and open source** (Decision 3) | **P** | **Open** under R3.4 (§2.1) | A route in §3 needing a core licence change |
| **Nothing released under Apache is taken back** (Decision 3) | **C** (Apache §2) | **Holds** absolutely (§2.3) | Nothing within the owner's power |
| **Services first** (Decision 4) | **P** | **Open**, demand unmeasured (`05 → §3`) | Fork 08 or 10 finding no clients, or a product outselling services |
| **Module inside the DevScene repository** (Decision 4) | **P** | **Holds** | Measured leakage, or a buyer or licensee asking for separation |
| **Offline key, no phone-home** | **P** | **Holds** as a choice, giving up the strongest lever found: Sidekiq's usage reporting (`04 → §2.2`) and CockroachDB's required telemetry (§2.4) | Measured leakage, or target customers accepting telemetry |
| **EE licence for the module** (`### How option A …`, decided 2026-11-24) | **P** on **F** grounds (only EE or commercial forms charge internal use, `04 → §2.1`) | **Holds** | Option B adopted, or §2.2 making a key-gated public folder weaker than private delivery |
| **Keys free at first** | **P** | **Narrowed** under R3.6: free keys postpone the only demand test a paid layer has (Inference) | A demand probe showing free keys convert |
| **A clone can patch the key; the licence forbids it** | **C** | **Holds**, with §2.2's caveat that a licence binds only protected code | A court treating key removal as circumvention (`04` OQ2) |
| **F1, LangChain earns from hosted LangSmith** | **F** | **Holds**; its Inference ("needs scale and hosting, which the decision excludes") is circular now that the exclusion is open | New LangChain revenue figures |
| **F2, Anthropic's terms bound every paid idea** | **C** | **Holds**, sharpened (`04 → §4.6`) | Anthropic changing its terms |
| **F3, "the open agent is free; team governance is what people pay for"; agent builders earn by hosting or acquisition** | **F**, thin (OpenHands; Flowise) | **Holds** as a reading | Fork 10's competitor pricing; fork 06 or 09 finding a self-run agent builder that sells licences |
| **F4, enforcement on the customer's machine is licence plus friction** | **F** | **Holds** (`04 → §2.2`) | A solo case enforcing more cheaply |
| **F5, "the copyright is the maintainer's alone"** (`docs/paid-team-layer-research.md:168`) | **F** | **Narrowed**: no other person's code is merged (§1); how much of the code is protected at all is open (§2.2) | A lawyer's reading of §2.2 |
| **F5, "outside contributions would first need a contributor licence agreement"** | **P** | **Narrowed**: Apache §4 and GitHub §D.6 let Apache inbound code sit in a differently licensed derivative (§2.1). A CLA still matters for clean ownership in a sale | — |
| **Paid sandboxing, local run quotas, paid Postgres adapter dropped; hosted runs and RagScene dropped** | **F**; **P** for the hosted two | First three **Hold** (PTL F3–F4; `05 → §2`); the hosted two are **Open** with Decision 1 | A vendor charging for one of the first three; fork 07 |
| **TraceScene free locally; agent builder free as a showcase** | **P** | **Open**: R3.6 removes the showcase reason; R3.2 asks whether DevScene is an agent builder | Fork 06 finding paid value there |
| **"Free is everything one person needs; paid is what only a group needs"** | **P** | **Holds** as a rule; PTL's own risk, a free core doing all a team needs, weighs more under R3.6 | Teams adopting the free core and never paying |
| **Relicensing future core releases, "for example under PolyForm Small Business or FSL"** | **F** on the mechanism | Mechanism **Holds** (§2.1). FSL **Falls** as an example: it does not charge internal use. PolyForm Small Business is **Narrowed**: it charges only companies of 100 people or $1M upward (`04 → §2.1`) | — |
| **Enforcement item 1, a licence "modelled on the Sustainable Use License or FSL"** | **F**, mistaken | **Falls** (`04 → §2.1`) | — |
| **Restricted distribution; trademark; merchant of record** | **F** | **Holds**; trademark unregistered (`04 → §2.2`) | Leaked credentials at scale; a refused mark |
| **Delivery order: C, then A, then B on leakage** | **P** | **Open**: forks 07–10 may add hosting, acquisition or no paid route | Their findings, or measured leakage for B |
| **Rejected: FSL** | **F** | **Holds** | A wish to charge competitors rather than teams |
| **Rejected: PolyForm** (no reason given) | **P** | **Holds**, with fork 04's reason | A target market of large companies only |
| **One-way dependency** | **P** | **Holds**, with a mechanism (`04 → §4.2`) | A paid feature needing a hook inside the core |
| **Studio holds no EE code** | **C** while free SignPath signing is wanted | **Holds**; SignPath not yet asked (PTL OQ2). Studio `dev` is Apache-2.0 (`gh api …/devscenestudio/contents/LICENSE?ref=dev`, Documented) | Buying a code-signing certificate (price not checked) |

### 4.2 `docs/second-runtime-port-decision.md`

| Claim | Kind | Status | What would reverse it |
|---|---|---|---|
| The withdrawal of the LangGraph port (opening) | **P** on **F** grounds | **Holds** in effect. The mechanism has changed since: planning runs on GraphScene through a script driver (#495 in `git log`; `devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py`) | A need LangGraph meets and GraphScene cannot (`01 → §5`) |
| `## 1.` The planning loop is already a graph | **F** | **Holds** (`01 → §6`) | A loop feature with no graph form |
| `## 2.` LangChain and LangGraph are one stack; none fits better | **F** from secondary comparisons | **Narrowed**: Microsoft Agent Framework was set aside as "tied to their vendors", yet fork 01 found it the closest competitor (`01 → §7`) | A hands-on check (`01` OQ1) |
| `## 3.` A checkpointer would be a second source of truth | **F** for DevScene | **Holds** for DevScene, not for adopters (`01 → §6`). Note that the flow host's walk store (`devscene-flow-host/src/devscene_flow_host/host/store.py`) already sits beside the ledger, a second store in a limited sense | That store diverging from the ledger in a real run |
| `## 4.` A port moves billing onto the API; $30–80 per planning phase | **F**, dependent on **C** (billing) | **Holds** while `claude -p` and the Agent SDK draw on subscriptions (`04 → §4.6`). **Narrowed** for a paid team tier, which fork 04 would route through API keys anyway (Inference) | Anthropic moving headless use to API billing (announced for 2026-06-15, paused) |
| `## 5.` The orchestrator has not missed a step; its judgment helps | **P**, the maintainer's observation | **Superseded** by a later choice: planning moved to a script-driven graph (#495), and #425 makes the graph driver the headless default. That move does not show the observation wrong | Logged orchestrator misroutes |
| **Missing:** why GraphScene rather than LangGraph | — | Still missing (`01 → §6`); a buyer or adopter will ask (Inference) | — |

### 4.3 `feat_devscene_flow_host_walker_task_prompt.md`

| Claim (`## Decided`) | Kind | Status | Commercial consequence; reversal |
|---|---|---|---|
| The flow host lives in this repository for good; GraphScene never imports it | **P** | **Holds** (`02 → §1`) | It is the free run engine, so it cannot be the closed part (`04 → §4.1`). Reversed by a decision to publish it separately |
| "Anything useful without DevScene goes into GraphScene" | **P**, with LangGraph's packaging as a **F** analogy | **Holds**; about 5% moves (`02 → §2`) | **Inference:** nothing generic can ever be the paid part, which costs little, since teams pay for governance and scale. Reversed if a generic piece proved saleable |
| Adopters never import it; it ships inside the `devscene` npm package; full cutover, `uv` required | **P** | **Holds** (`02 → §3`) | Every free flow depends on it; the next release puts it on registries and mirrors (§2.3). Reversed by a separate package (#425) or a bash fallback |

---

## 5. What falls, in short

- **Falls:** PTL's Sustainable Use / FSL enforcement lead; FSL as an example of charging team use.
- **Narrowed:** "copyright is the maintainer's alone" (only human contributor; protectability open); "a CLA first"; PolyForm Small Business, which charges only large companies; keys free at first; Port `## 2.` and `## 4.`.
- **Open again:** no hosting (a preference, not a finding); the governance-only line; the suite staying wholly open; the delivery order; the showcase rationales.
- **Superseded, not wrong:** Port `## 5.`
- **Holds, with a stated reversal:** Apache's grant; F2; the EE choice; one-way dependency; Studio's SignPath constraint; the generic-to-GraphScene rule; the flow host as the free engine.

---

## Open questions

1. **Lawyer:** does relabelling or removing licence files in rewritten history have any effect, or create a misrepresentation risk?
2. **Lawyer:** how much agent-written, human-planned and human-reviewed code is protected in the EU, under the maintainer's national law, and in the US; what that does to enforcing an EE, BSL or commercial licence; how to state it in an acquirer's IP warranties.
3. **Lawyer, only if a buyer's diligence asks:** whether #211 and #323 owe anything to #208 and #256 (§1 finds no verbatim reuse beyond idioms).
4. **Maintainer:** any licence change for `graphscene/` and `devscene-flow-host/` future versions, decided before the npm release that first ships them.
5. **Maintainer:** opt out of the GitHub Archive Program or not; legally nothing, at the cost of a public record.
6. **Maintainer:** a CLA, or a DCO plus licence grant, before the first merged outside contribution.
7. **Price check:** a paid Windows signing certificate, the trigger that would free Studio's licence choice.

## Fork verdict

Rewriting history, going private, deleting the repository or starting a new one achieves nothing legally: every Apache-2.0 copy already received stays Apache (the forks, npm, npmmirror, and unknown clones, most of them automated, §1). As the only human contributor, with no merged outside code, the maintainer can already relicense every future version. The steps buy only a thinner public footprint for GraphScene and the flow host, at the cost of the record buyers, sponsors and clients read. No precedent rewrote history. If a change is wanted, make it forward, per package, before the next npm release ships the Python packages, with a lawyer.

One risk weakens every restrictive licence: much of the code is agent-written, and how much of it copyright protects is unsettled beyond the US's now-final rule for wholly machine-made work. Of the earlier decisions (§5), Apache's constraint and the evidence-backed findings hold, each with a stated reversal; no hosting, the governance-only line and the delivery order are preferences, open again; two licence leads were mistaken; Port §5 is superseded, not refuted. Confidence: high on the mechanics; moderate on the AI-authorship reading.

## Review response

Review: `reviews/11-relicensing-and-past-decisions.md`. Each claim was re-checked before it was applied.

- **MF1:** applied. "Nearly half (46%)"; the hosting point is now an Inference about large vendors, left to fork 07. Status stays Open.
- **MF2:** applied. The F5 row is split and Narrowed; the verdict reads "the only human contributor".
- **SF1:** applied. 300 at `39db386a`, 308 at the branch tip; the synthesis should note that fork 09 counted the tip.
- **SF2:** applied (`--merges` → 0, verified).
- **SF3:** applied. Public by 2026-09-10 (outside star, verified); the second star is the maintainer's own.
- **SF4:** applied. The diff overlap was re-run and gave the same 14/123 and 9/260 counts, all idioms; OQ3 downgraded.
- **SF5:** applied. Docket cited; denial 2026-03-02 verified; the D.C. Circuit quote marked Unverified.
- **SF6:** applied. The Voss resolution (verified vote and reference) added: non-binding, text unread, national law a Lawyer point.
- **SF7:** applied. The verdict no longer counts cloners.
- **SF8:** applied. PolyForm Small Business Narrowed; FSL Falls.
- **SF9:** applied. Port §5 is Superseded, not Falls.
- **SF10:** applied. Every Holds row now has a reversal condition, Port §3's store included.
- **SF11:** applied. The EE licence is P on F grounds, with the reversal given.
- **SF12:** applied. The delivery order is Open, with its reason; the status vocabulary is defined above §4.1.
- **SF13:** applied. Primary sources (#495, `planning_driver.py`, #425) replace Synthesis R2 headings; the short name is defined in the header.
- **SF14:** applied in part. §2.4 cut to Sentry and CockroachDB, §4.3 and §2 trimmed: about 4,280 words (`wc -w`) before this section, still above 4,000, because the reversal column SF10 asks for adds length.
- **NtH1:** applied. CockroachDB telemetry is Documented from its licensing FAQ.
- **NtH2:** applied. Software Heritage stays Unverified, with the access-denied fact; the API checks are in §1.
- **NtH3:** applied. GitHub Terms §D.6 added (verified).
- **NtH4:** applied. An agent-builder row is added to §3.
- **NtH5:** applied. §2.2 states which Anthropic terms bind which use.
