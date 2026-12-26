# Team features research — synthesis

**Who reads this:** the maintainer, deciding where DevScene's team features (roles, permissions, approval flows, shared policy, budgets, team views) live: in the harness, in DevScene Studio, split between them, or on GitHub. Also what each placement means for revenue and licensing, and how Studio issue #28 should be worded. **It owns:** the merged answer of four forks; where they disagree and how that is resolved; one proposed decision; one de-duplicated list of open questions. **It does not own:** the evidence. Each finding is cited to the fork section that holds it, and its sources are cited there. Nothing was re-researched.

## How this was researched

Supervised session, **2026-12-04**, branch `chore_team_features_research`, cut from `dev`. A shared brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)) set the work. Four forks ran in parallel. Fork 03 did not read the others. Each fork had one review and one revision, answered in its own `## Review response`.

| Fork | Review (MF / SF / NtH) | Final state |
|---|---|---|
| [`01-enforcement-and-layering.md`](01-enforcement-and-layering.md) | [FAIL](reviews/01-enforcement-and-layering.md) (2 / 8 / 5) | All applied. Two more start routes and two control gaps were traced. Approval was rewritten: no new primitive for now. Effort went from "small" to "moderate" |
| [`02-harness-standalone.md`](02-harness-standalone.md) | [FAIL](reviews/02-harness-standalone.md) (3 / 6 / 4) | All applied, one in part. Local runs are now out of scope for enforcement. Every list is capped by the edited-workflow route. An admin-held list was added |
| [`03-market-placement-precedents.md`](03-market-placement-precedents.md) | [FAIL](reviews/03-market-placement-precedents.md) (2 / 6 / 6) | All applied, a few in part. Vibe Kanban was re-cast as a launcher. The Claude Code precedent is now about *where* policy lives. TFE was added |
| [`04-licensing-by-placement.md`](04-licensing-by-placement.md) | [FAIL](reviews/04-licensing-by-placement.md) (3 / 6 / 4) | All applied, length in part. FCL and PolyForm variants were added. H is no longer ranked down as "free for ever" (R4.1). The verdict now splits on what teams pay for |

All four forks run between 4,600 and 5,000 words, over the brief's 4,000, mostly in tables and review responses.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented**, **Inference** (this synthesis's own unless attributed), **Unverified**. **Lawyer** marks points that need a lawyer before any licence or sale. This is not legal advice. `01 → §3` means fork 01, section 3. **PTL** is `docs/paid-team-layer-research.md`, **SIL** is `docs/scene-integration-layer-research/README.md` and **SME** is `docs/studio-manager-edition-research/README.md`. Placements are named as in the brief: **H** harness owns, **S** Studio owns, **P** primitives split, **G** GitHub owns.

---

## 1. The answer in brief

- **The lean holds for what Studio shows and names, not for what it would enforce.** Runs start from five routes: the trigger label, `repository_dispatch`, the Run workflow form or `gh workflow run`, a watcher drop, and a local inbox. None of them passes through Studio (`01 → §3`, Documented from traced code). So a role or permission held only in Studio is advisory UI. Anyone with the web UI, `gh` or the CLI gets past it (`01 → §3.1`; `02 → §3, S`). Fork 03 reaches the same rule from about twenty-five other tools: enforcement sits where every run passes (`03 → §5`, R1).
- **The working shape is G, then P, then S**, and all three forks that propose a boundary agree on it (`01 → ## Proposed decision`; `02 → ## Proposed decision`; `03 → ## What transfers`):
  - **GitHub** is the identity source and owns repository roles, merge gates, CODEOWNERS, rulesets, and environment reviewers where the plan allows them.
  - **The harness** owns small, role-free enforcement primitives: who may spend the credential, the trigger label as the approval, a per-run budget cap, actor-named state changes, and the status enum.
  - **Studio** owns role names and their mapping onto the harness's lists, approval UX, columns and placement, the layout per role, cross-repository policy authoring, combined analytics and audit export.
- **The harness already has most of this without the name.** `DEVSCENE_RUN_ACTORS` is a role. The trigger label already separates who requests a run from who approves it. Kill switches, per-repository policy and actor-named comments are there too (`01 → §1.1`; `02 → §1`). The proposal extends what exists. It is not a new direction.
- **Two gaps should close before any role work** (`01 → §5.1` item 1, Documented):
  - A non-`User` `repository_dispatch` sender passes without either allow-list being read (`scripts/remote-run.sh:4600-4611`).
  - Pause and stop sent from the Run workflow form check no list (`remote-run.sh:3770-3790`, `:3267-3277`).
- **Every list has a ceiling.** Any writer can edit a repository variable and can dispatch an edited workflow from a branch. A list therefore rises above `write` access only on a private Team or Enterprise repository with a push ruleset that blocks workflow edits (`02 → §1`, `§2`; `01 → §2`). The docs do not say so today (`02 → §4` item 1).
- **Revenue: P keeps the most options open, but under P the gate is free.** What P can charge for is Studio's views, mapping UX, analytics and audit, not control. Charging for the gate itself needs one of two things: H with a separately licensed module (EE, FCL or commercial-with-source), or a hosted gate (`04 → §6`). In the market, identity-tied bundles and control planes earn. No vendor sells a run-approval flow, and agent output is approved through the forge's PR review (`03 → §5`, R5, R9).
- **Studio #28 should be narrowed**, not reversed (§5).

**Confidence:** high on where enforcement points sit and on GitHub's plan limits, from traced code and GitHub's docs. High on the licence texts. Medium on which primitives teams need beyond today's label approval. **Low on whether any team feature sells**: no team was asked and no conversion data was found (`03 → §4`; `04` verdict).

---

## 2. Where each feature is enforced

From `01 → §3`, condensed:

| Feature | Changes a run? | Enforcement point | Owner |
|---|---|---|---|
| Start a run | Yes | Harness gates on the GitHub routes; the machine owner on the local route | P on G |
| Approve before start | Yes | Today: the trigger label (route 1 only) | P: label now, a second signal only on evidence |
| Pause, resume, answer, stop, review | Yes | Comment commands are gated by the list; the Run workflow form and branch deletion are not | P, with new gates if teams need a control role |
| Merge approval | No (after the run) | GitHub branch protection, reviews, CODEOWNERS | G |
| Budgets | Yes | The job or the watcher (`ROADMAP.md:118`), or provider workspace limits | P per run; provider for totals |
| Shared policy | Yes | Read by the harness, authored anywhere | P reads, S authors |
| Analytics, audit export, board layout, roles shown | No | None: views | S |

**Inference.** Every feature that changes a run is enforced in the harness or in GitHub. Every feature that only reads can live in Studio entirely. This one line is the architectural answer the brief asked for.

**Policy must live beyond the reach of those it constrains.** Claude Code's managed settings enforce only from admin-writable locations; Anthropic's docs call a user-writable location "not an enforcement channel" (`03 → §6`, Documented). For DevScene, a policy file on the run's own branch is advice, not enforcement. The candidates for where policy lives (`01 → §5.1` item 5; `02 → ## Proposed decision` item 3; `03 → §6`):
- read from `origin/<default>` only, as the job-surface check already does (`docs/remote-execution.md:1009`);
- CODEOWNERS plus a ruleset on the policy path;
- an environment variable, which only admins (or the owner, on Pro) can set and which overrides a repository variable;
- an org-level config repository.

Which one is the default is open (§8).

---

## 3. The harness on its own

The direction the maintainer asked for (`02`, whole fork). Without Studio, under the proposed shape:

- **2 people:** the same as today. On Pro, the allow-list can move to an environment variable that only the owner can change (`02 → §3`, summary table).
- **10 people, private repository on Team:** flat per-action lists, the label as approval, merge gates, CODEOWNERS, and a push ruleset that makes the list stronger than `write`. **No named reviewer can be required before a run starts**: environment required reviewers are public-only on Free, Pro and Team (`02 → §2`, Documented).
- **50 people, many repositories:** strong on Enterprise (organisation rulesets, custom roles, environment reviewers on private repositories). Lists are per repository, and they drift unless an org-level policy source is added.
- **Local runs, every placement:** no actor model. The boundary is whoever owns the machine and the credential; the team's merge gates bound what reaches shared code (`02 → §3`; `01 → §3`). A cost cap the watcher reads is a guard for honest users, not a control.
- **Every primitive defaults to today's behaviour** when it is unset (`02 → §4` item 4).

**What S would do to the standalone harness:** take nothing away, add nothing. A Studio-less team keeps today's allow-list. Anything Studio added would not reach it (`02 → §3`, S).

**What Studio loses if the harness stays fully generic:** enforcement and data, not presentation. Studio still needs a run's source Issue, its actors and a repository key from the harness (`02 → §5`).

---

## 4. Revenue and licence: what each placement leaves open

From `04 → §6` and `03 → §5–§6`:

| | Gate chargeable | Views, analytics, audit chargeable | Harness stays Apache | Market precedent that earns |
|---|---|---|---|---|
| **H, Apache** | Only in later versions (R4.1) | Later versions | Yes | None directly (Airflow, Argo CD earn on hosting) |
| **H, EE / FCL module** | **Yes** | Yes | No: one folder is not | n8n, GitLab EE, Coder, Grafana: earn at scale |
| **S** | No: advisory | Yes | Yes | None found for a pure viewer |
| **P** | No: the primitives are Apache and usable without Studio | **Yes**, in Studio | Yes | Claude Code settings plus console; Temporal plus Cloud; Terraform CLI plus TFE (self-managed) |
| **G** | No | Yes, in Studio | Yes | Earns for GitHub, not the tool |
| **Hosted gate** (`04 → §3`, added) | Yes, with no licence needed | Yes | Yes | HCP Terraform; at operator risk |

**Findings carried into the decision:**
- **The 2026-11-30 objection is answerable for new code.** "Clone, strip the key, resell" is a breach under EE, commercial-with-source, BSL, PolyForm Noncommercial, ELv2, FCL (key-gated parts) and a closed binary. It is not a breach under FSL, PolyForm Shield, Sustainable Use or AGPL, because those leave unpaid internal use free (`04 → §2`). For a solo maintainer, practical enforcement is buyer compliance and the trademark under every licence (`04` verdict). This bears on R4.2's reopening test: a governance variant can hold *legally*. Whether it pays is a separate question.
- **What the market charges for is not approvals.** Basic roles are free. Custom roles, audit, SSO and org policy are paid, tied to seats and identity (R2). GitLab Ultimate is 56% of ARR, and HashiCorp earned 84% of FY2024 revenue from self-managed licences and support (`03 → §4`, Documented). Under G, the identity-tied paywall (SSO, SCIM, sign-in audit) stays with GitHub (`03 → §7`). DevScene's candidates are therefore cross-repository analytics, audit export and central policy, not run approval (`03 → ## What transfers` item 5).
- **The one board-over-agents case is a warning, not a test.** Vibe Kanban charged $30 a user for collaboration from 2026-02-03, and its company closed on 2026-04-10 across a mostly free base. Vibe Kanban launched the agents itself, so it does not test S for a pure viewer (`03 → §3`).
- **Licence facts to act on** (`04 → §4`, Documented):
  - **The Python packages are already out under Apache.** SIL-11's window for relicensing them closed with npm `devscene` 0.7.2 (2026-11-30), which ships `graphscene` and `devscene-flow-host` under Apache. Under R4.1 that is a cost, not a block.
  - **Studio's licence can still be set freely**, pending one check. Studio has no release and no users, but `admin-devscene` authored four merged PRs (#21, #23, #26, #27). Fork 04 marks this Unverified: the account was created 2026-11-27, has write access, and one of its commits carries `Co-authored-by: Firu Daniel`.
  - **Neither repository has a CLA or DCO.**

**Inference.** P is the choice that keeps the most open. The harness stays generic and Apache. Team code lands first in Studio, whose licence is still open. The primitives are the seam if evidence later favours a harness module or a hosted gate. Fork 04's sequencing rule follows from this: decide the licence of team code before it is merged to `dev`, which is public (`04 → ## Proposed decision` item 1).

---

## 5. Studio #28: decided wording

Updated after the maintainer's decisions (§11). The forks' variants differed on whether the harness carries an approval primitive; §11 D3 drops approval entirely, so the harness gains no approval vocabulary at all.

> **Decision (2026-12-04):** Roles come from GitHub (repository roles and teams). The DevScene harness maps its few actions (start a run, steer it, answer it) onto GitHub logins through its actor list, and enforces that on remote runs. GitHub enforces pushes and merges. Studio owns board columns, card placement, display names for roles, the layout per role and team views; it reads, and when it acts it acts as the signed-in user through the harness or `gh`. It never decides who may do what. There is no approval flow: a listed person moving an Issue to In progress (adding the trigger label) starts the run, and the only human approval is the merge. The harness has no knowledge of columns, role names or approvals.
> **Reason:** runs start from labels, `repository_dispatch`, the Run workflow form, watcher drops and local inboxes, and none of these passes through Studio, so a permission held only in Studio would be advisory. Approving the start of work is not how teams work; the start of a run only spends the credential, which the actor list already gates, and people outside that list have no write access anyway (DevScene `docs/team-features-research/README.md` → §1, §2, §11).

In #28's own scope:
- **§2 row:** record the text above instead of "Studio owns the column list, placement and all team features".
- **Background:** drop the "Pending approval" example; columns may still differ by role, but not for approvals.
- **§7 row:** keep it, with the trigger renamed from "the roles and permissions feature" to "role-dependent views", and its example changed away from an approval column.
- **§6 asks:** keep the `Run.issue` ask; add `startedBy` and `pausedBy`, and whether the signed-in user is on the actor list, so Studio can grey out actions it would be refused (`01 → §5.3`). Greying out is a courtesy; the harness's refusal stays the authority.
- **#29:** unaffected.

---

## 6. Where the forks disagree

| Point | Forks | Resolution |
|---|---|---|
| Does the harness need an approval-wait primitive? | 02 proposes one (`approve` list plus a run that waits for a signal); 04's wording allows one; 01 shows the label already splits requester from approver and that a second signal is checkable only at the `open`/`run` gate where all routes meet | **01's option (i) now**: keep requesters off the start list, so the label is the approval and "Pending approval" is an open Issue without it. Option (ii) only if teams ask for "listed starters still need approval". Fork 03 adds that no vendor sells run approval. **Superseded by §11 D3: no approval at all** |
| Where an admin-held list lives | 01: default-branch config or repository variables; 02: an environment variable (needs no new file, but every list-reading job must name the environment) or a committed default-branch list; 03: four options | **Open** (§8 Q4). Whichever is chosen, it is stronger than `write` only behind a push ruleset |
| GitHub environments as a native run gate | 02 lists it where plans allow; 01: approval is per job, so continuations, poller resumes and review rounds would each wait again | Fits only an approve-each-job policy. Not a default (`01 → §5.1` item 4) |
| Is enforcement free? | SME §3 and PTL say it stays free; 03 and 04 say that is a licence choice (n8n, GitLab, Coder enforce paid features in the engine) | A licence choice, kept open (R4.1, R4.2). Under P as proposed, it is free |
| Effort of P | 01 first said small; its review showed the control routes are not uniformly gated | **Moderate**: the two gaps, actor fields, and per-action lists only on evidence |

---

## 7. What changes in earlier documents

These are notes for later hand edits; nothing outside this folder changes on this branch.
- **PTL → `### The free / paid line`** puts per-member rules, approvals, budgets, shared policy and audit export in one paid layer. Read it as split by placement: enforcement in the harness or GitHub, authoring and views anywhere (`02 → §6`). **PTL → `### F3`** ("team governance is what people pay for") holds only bundled with identity, audit and seats (`03 → §7`).
- **SME → `## 3.`** says enforcement "must run inside DevScene's CLI and so stays free". The first half holds. The second half is a licence choice, not a technical consequence (`03 → §7`; `01 → §5.4`).
- **Studio `research/product-startup-research/05-harness-integration.md`** § "Status → board column": superseded on ownership, as #28 already plans.
- **`docs/remote-execution.md:908`** calls the run-actor list what "keeps a credential to the people it may serve", without the writer-editable caveat (`02 → §4` item 1).

---

## 8. Open questions

Merged and de-duplicated from the four forks.

1. ~~**Is `admin-devscene` your own account?**~~ **Answered (maintainer, 2026-12-04): yes.** Studio has one copyright holder, and its licence can be set or changed freely (`04 → §4.2`).
2. ~~**Should pause and stop from the Run workflow form, and stops by branch deletion, stay open to every writer?**~~ **Answered (maintainer, 2026-12-04): yes, they stay open for now.** They spend no credential; the docs should say they are open to writers (`01 → §5.1` item 1).
3. ~~**Do teams want a run approved before it starts?**~~ **Answered (maintainer, 2026-12-04): no.** Approval is dropped entirely; the merge is the human gate (§11 D3).
4. ~~**Where should an admin-held list live?**~~ **Answered (maintainer, 2026-12-04): not now.** Today's repository variable stays; hardening is a later option (§11 D1).
5. **Tests on `harness-gate12`** (GitHub behaviour, all answerable by a test):
   - Does a GitHub App's `repository_dispatch` report `sender.type` `Bot`? (`01` OQ2)
   - Do variable edits reach the audit log on Free and Team? (`01` OQ1)
   - Does a push ruleset on `.github/workflows/**` and `<scriptsDir>/**` stop an edited-workflow dispatch end to end? (`02` OQ2)
   - Does `role_name` read `maintain` for a maintainer? (`02` OQ3)
6. **Can a custom deployment protection rule approve a run's own continuations**, so that the native gate fits unattended runs? It is Enterprise only. — *GitHub docs or a test* (`01` OQ6).
7. **Which GitHub plans and repository visibilities do likely adopters' company repositories have?** This decides whether G's named pre-run reviewer is usable. — *A test with teams* (`02` OQ1).
8. **Where does a per-member budget total live without a shared store?** — *Maintainer, with the run-state record research* (`01` OQ7).
9. **Do teams pay for control (the gate) or for views and audit?** Do they ban AGPL or require an OSI licence? — *A test with teams* (`04` OQ7).
10. **Lawyer points:** the licence of a template `init` writes into an adopter's repository; circumvention of a licence check in a closed Electron app; NOTICE duties when reusing Apache files in a closed version; how much agent-written code copyright protects (`04` OQ2–OQ5).
11. **SignPath:** does the developer Studio stay eligible next to a separate closed team app? — *SignPath Foundation* (`04` OQ6).

---

## 9. What to do first

Inference, ordered; nothing here is scheduled by this research.
1. **Narrow #28** with §5's wording before #29's plan reads it.
2. **File one harness fix issue** for the dispatch gap: hold non-`User` dispatch senders to `DEVSCENE_TRIGGER_ALLOWED_BOTS`. Pause and stop stay open to writers (Q2), which the docs should state. Separately, document the list's real strength and the approval that already works (`02 → §4`). These are small and free under every placement.
3. ~~**Answer Q1.**~~ Done: the account is the maintainer's.
4. **Leave per-action lists unbuilt** until Q9 has answers from real teams; approval primitives are dropped (§11 D3). Studio's board is built with constant columns (#29) and the §7 trigger row stays deferred.

---

## 10. Verdict

Team features split cleanly by one test: anything that changes a run must be enforced where runs start. That is the harness or GitHub, never Studio alone, because runs start from labels, dispatches, the Run workflow form and local inboxes with no desktop app present. So the maintainer's lean is right for roles as names, role-to-permission mappings, approval UX, board layout and team views, which Studio can own entirely. It is wrong for enforcement, which stays in the harness as role-free primitives (lists, the trigger label, budget caps, statuses) on top of GitHub's own permissions. The harness stays a generic developer tool under this split: it never names a role or a column. On revenue, this placement keeps every route open: Studio's licence is still free to choose, the primitives are the seam for a later paid module or hosted gate, and the precedents point at analytics, audit and central policy rather than approvals as what buyers pay for. It does not show that any of it sells. Confidence: high on the architecture, medium on the primitive set, low on revenue.

---

## Maintainer note received during the research

During the research, after the forks were launched, the maintainer added this. It was deliberately **not passed to the forks**, so as not to steer them. Paraphrased: if GitHub supports roles and permissions, adopters would likely feel safer leaving them there than recreating them in the harness, especially where secrets are involved; DevScene may still offer team features that go beyond roles and permissions.

**How the evidence reads against it** (Inference):
- **It agrees on identity and roles.** All three forks that propose a boundary take identity, repository roles and merge approval from GitHub (G). Fork 03 finds this is how agents on GitHub already work (R5).
- **It covers less than "all of these".** GitHub has no notion of who may spend the Claude credential, of a run's budget, or of pausing a run. On Free, Pro and Team private repositories it cannot require a named reviewer before a job starts (`02 → §2`). So a thin, role-free layer in the harness is still needed for anything that acts on a run. It reads GitHub's signals rather than duplicating GitHub's user directory.
- **It also helps on secrets.** None of the proposed primitives is a secret. They are lists, a label and a cap. The one credential stays where it is today. Reading organisation-team membership would need a new token in jobs that today read no secret (`01 → §5.1` item 2). That argues for logins first and teams later, in line with the note.
- **"Beyond roles and permissions" is where the forks put the paid surface:** cross-repository analytics, audit export, central policy authoring and drift reports (`03 → ## What transfers` item 5; `04 → §6`).

---

## 11. Maintainer decisions (2026-12-04)

Taken after reading this synthesis. They win over any fork proposal that reads otherwise.

- **D1. The run-start guard stays at today's strength.** The actor list (`DEVSCENE_RUN_ACTORS`) and the trigger label hold for everyone without write access; a writer can get around them only by editing the variable or a workflow, which leaves a trace in git history or the audit log. That is accepted as enough, and fair, for now. Admin-held lists and push rulesets stay a later option, not a plan.
- **D2. Local runs are outside team rules.** A local inbox run belongs to whoever owns the machine and its credential. Team control is at push and merge, under GitHub's rules.
- **D3. No approval flow, in the harness or in Studio.** Nobody approves the start of work: a listed person adding the trigger label starts the run, and the human approval is the merge. Gating who may spend the credential is the actor list's job, and outside contributors are not on it and have no write access. This drops option (ii) of `01 → §4`, fork 02's `approve` list and approval wait, and #28's "Pending approval" column. It matches fork 03's finding that no vendor sells run approval and agent output is approved at PR review (`03 → §5`, R5, R9).
- **D4. Roles stay on GitHub; DevScene maps onto them; Studio names and shows them.** GitHub supplies identity, repository roles and teams, and enforces push and merge. The harness maps its actions onto GitHub logins. Studio gives roles display names, decides the layout per role and shows team views. Studio only reads, and acts as the signed-in user; it never decides.
- **D5. Pause and stop stay open to every writer** (§8 Q2), and **`admin-devscene` is the maintainer's account** (§8 Q1).
- **Still open:** the dispatch-sender gap (§9 step 2) is a fix, not a decision; per-action lists and budget caps wait for evidence (§8 Q9); licence and revenue routes stay open as §4 describes.

---

## 12. Where Studio gets its role and permission data

Inference, from §11 D4 and `01 → §5.2–§5.3`, for Studio's planning. Under D1 and D3 Studio writes no policy: fork 01's "Studio writes role mappings into repository variables or a policy file" falls away, since there are no per-action lists or approval signals to write.

| What Studio needs | Source | Exists today? |
|---|---|---|
| Who the user is | The signed-in `gh` account (`gh api user`) | Yes |
| The user's GitHub role on each repository | `gh api repos/{o}/{r}/collaborators/{login}/permission` → `role_name` (read, triage, write, maintain, admin) (`02 → §2`, [W13]) | Yes (GitHub) |
| Team membership, for team views | `gh api orgs/{org}/teams/...`; organisations only, and the user's token needs `read:org` | Yes (GitHub) |
| Whether the user may start or steer DevScene runs | The harness's actor list. Proposed: the harness reports it in `--json` (e.g. `actors` or `canStart`), so Studio does not read Actions variables itself | **No: a new harness ask** |
| Who started, paused or stopped a run | Proposed `startedBy` / `pausedBy` on `runs list` / `runs show` / `runs watch --json` (`01 → §5.3`); today the actors exist only in comments, labels and git | **No: a new harness ask** |
| A run's source Issue | `Run.issue` (#28 §6 ask) | **No: already asked** |
| Role display names and layout per role | Studio's own mapping from `role_name` (and team) to a display role and a column layout, a constant in `src/shared/domain` first; local to the user, since it decides nothing | Studio's to build |

**One example mapping** (illustrative, Studio's to choose): GitHub admin or maintain → "Lead"; write and on the actor list → "Developer"; write, not on the list → "Contributor"; read or triage → "Viewer". The harness and GitHub enforce; Studio uses the mapping only to choose a layout and grey out actions the harness would refuse.
