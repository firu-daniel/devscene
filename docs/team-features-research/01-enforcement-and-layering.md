# Team features research — Where each team feature must be enforced, and so where it can live

**Who reads this:** the maintainer settling Studio #28's wording before the board in #29 is planned, and whoever writes the synthesis. **It owns:** an inventory of the team features the harness and Studio already have under other names; the point where a run actually starts or changes state, for each team feature; the security consequence of placements H, S, P and G; and a proposed boundary with its contract. **It does not own:** the standalone story for teams of 2, 10 and 50 (fork 02), market precedents (fork 03), licence options (fork 04), or prices.

## How this was researched

- **Date and route.** 2026-12-04. Read this branch (`chore_team_features_research`, cut from `dev` at `816b37c6`) and Studio as checked out at `5dd40a4`, plus Studio #28 and #29 through `gh issue view`. GitHub's docs were fetched on 2026-12-04 for the primitives; every web citation below carries that retrieval date unless it says otherwise. Only read-only commands were run.
- **Sources.** `scripts/remote-run.sh`, the four templates in `cli/templates/github/workflows/`, `cli/src/remote/githubActions.ts`, `cli/src/doctor/checks.ts` and `branchProtection.ts`, `docs/remote-execution.md`, `docs/github-run-control.md`, `docs/github-issue-trigger.md`, `docs/watcher.md`, `docs/team-accounts-research.md`, `plugin/commands/read-mention.md` and `branch-pause.md`, `plugin/hooks/README.md`, `schemas/devscene.config.schema.json`, `ROADMAP.md`; Studio's `src/shared/domain/run.ts` and its `research/`.
- **Three kinds of statement.** **Documented**: a source says it (`path:line`, `path → ## heading`, or a URL). **Inference**: my own conclusion. **Unverified**: no checked source says it, or sources disagree.
- **Searches that found nothing.**
  - The config schema has no `role`, `approval` or `budget` key.
  - No workflow template has an `environment:` key.
  - `cli/src` has no `runs list|show|watch` verb. Studio's `--json` contract exists only as a sketch (`research/product-startup-research/05-harness-integration.md:148-216`).
  - `scripts/autonomous-watcher.sh` never reads `DEVSCENE_RUN_ACTORS` (0 matches).
  - Studio's `src/` has no role, permission or approval code.
  - Studio's `07-recommendation.md` §2 and §7 hold no team-feature decision yet. #28 is the issue that would add one.
- **Pages that answered only in part.** The CODEOWNERS page has no plan statement. The protected-branches page states plans only for branch restrictions. GitHub's REST page for `repository_dispatch` names only the classic `repo` scope.

---

## 1. What already exists that is a team feature under another name

### 1.1 The harness

| Mechanism | What it is in team terms | Where it is enforced | Source |
|---|---|---|---|
| `DEVSCENE_RUN_ACTORS` | **A guard on who may spend the credential**, not a role over run control. The docs name it "Who can spend the credential". One list covers start, comment commands, answers and reviews. Unset, it admits the owner of a user-owned repository alone, and nobody in an organisation's repository. `*` admits every writer | `run_actor_listed` and `authorise_actor` in `remote-run.sh`; the gate step in the `open`, `run`, `deliver` and `collect` jobs | Documented: `docs/remote-execution.md:1005`, `:524-533`; `scripts/remote-run.sh:4375-4403`, `:4435-4461`; `devscene-run.yml:515`, `:648`, `:1122`, `:1237` |
| Write check | **A floor of `admin` or `write`** (maintain reads as `write`). Triage is refused, because applying labels and commenting need only triage | `authorise_actor`, through the collaborator-permission API. Label and comment routes only | Documented: `docs/github-issue-trigger.md:161-165` |
| `DEVSCENE_TRIGGER_ALLOWED_BOTS` | **A service-account entry.** A listed bot may start a run by label and command it by comment | `authorise_actor`. Label and comment routes only; the `repository_dispatch` route never consults it (next row) | Documented: `docs/github-issue-trigger.md:164`; `scripts/remote-run.sh:4600-4611` |
| `repository_dispatch` `harness-task` | **A start route for "any other adapter (a Jira rule, a script)"**. A `User` sender is held to the list, with no permission call. A sender with no type fails closed unless the list is `*`. **"Any other sender type is the token's, and passes"**, and neither list is read | `devscene-trigger.yml:107-108` → `remote-run.sh trigger` | Documented: `devscene-trigger.yml:26-32`; `scripts/remote-run.sh:4600-4611`; `docs/github-issue-trigger.md:179` |
| Trigger label | **An approval.** "Applying the trigger label means 'run this text as a task'": the labeller vouches for text that someone without write access may have written | `devscene-trigger.yml` (`issues: labeled`) | Documented: `docs/github-issue-trigger.md:185`; `devscene-trigger.yml:104-106` |
| `@dev-scene pause\|resume\|stop\|clear\|answer\|status` and mentions | **Run control by comment**, held to the write check and the list. A mention is read by a session with read-only tools (`Read`, `Grep`, `Glob` under `--restricted`), and code checks its decision against a closed set | `devscene-control.yml` → `remote-run.sh control` | Documented: `docs/github-run-control.md:113`, `:146-160`, `:431-439`; `plugin/commands/read-mention.md:21-24` |
| Run workflow form with `action: pause` or `stop` | **Run control open to every writer.** These are "jobless marker runs" (`docs/remote-execution.md:314`). The gate steps exist only in the `open`/`run`/`deliver`/`collect` jobs (`devscene-run.yml:502`, `:603`, `:1108`, `:1219`). A running job honours a pause by matching the run title `devscene pause <branch>` (`remote-run.sh:3770-3790`). A stop is detected the same way: the newest stop run is newer than the newest run of that branch (`:3267-3277`). Neither check reads who dispatched it | GitHub's write requirement for `workflow_dispatch` | Documented, as cited |
| Closing or deleting | Closing the issue or pull request is authorised the way a command is. **Deleting the branch stops the run, with no list check**, because "a stop spends no credential" | `devscene-control.yml` | Documented: `docs/github-run-control.md:449` |
| `DEVSCENE_REMOTE_STOP` / `AUTONOMOUS_STOP` | **An admin kill switch**, one for remote runs and one for local runs | Every job and poller tick; the local watcher | Documented: `docs/remote-execution.md:185`; `docs/watcher.md:376` |
| `PAUSE`, `RESUME`, `STOP` marker files | **Local run control**, open to whoever can write files in the run copy | The run's own session and the watcher | Documented: `plugin/commands/branch-pause.md:32-43`; `docs/watcher.md:354`, `:376` |
| `--max-budget-usd` | **A budget, for mention sessions only** (US$1). The run-level budget governor is still open | `remote-run.sh` | Documented: `scripts/remote-run.sh:1753`, `:7628`; `ROADMAP.md:118` |
| Draft pull request; the flow never merges | **Merge approval stays with a human on GitHub** | GitHub branch protection | Documented: `docs/github-run-control.md:343` |
| `protectedBranches`, its guard, and doctor | **Per-repository policy.** The guard refuses pushes to protected branches in the session; doctor checks the branch rules on GitHub | `autonomous-protected-branch-guard.sh`; `branchProtection.ts` | Documented: `plugin/hooks/README.md` guard table; `cli/src/doctor/branchProtection.ts:1-20` |
| Actor named in records | **Audit.** Replies name the actor; the task prompt names the labeller; review files carry `## Review by @<login>`; the registry keeps `paused_by`; run analytics are committed | GitHub comments; committed files | Documented: `docs/github-run-control.md:124`; `scripts/remote-run.sh:4663`, `:6997`; `docs/watcher.md:253-262` |
| Status vocabulary | **The board's raw input**: `running`, `completed`, `parked`, `park_loop`, `paused`, `failed`, plus GitHub's state labels | Watcher registry and state labels | Documented: `docs/watcher.md:30-41`; Studio `05-harness-integration.md:183-191` |

**Inference.** The harness already has one guard on who may spend the credential, an approval (the trigger label), kill switches, per-repository policy and an audit trail that names actors. Its run control is **not** uniform:
- comment commands are held to the list;
- pause and stop from the Run workflow form, branch deletion and the poller are open to every writer;
- an App's `repository_dispatch` bypasses every list.

None of this uses product words such as "role", "lead" or "approval column". That makes it placement P in substance, with gaps.

### 1.2 Studio

| Item | Source |
|---|---|
| `columnOf(run)` maps status to column, as a constant in `shared/domain` | Documented: `src/shared/domain/run.ts:31-46` |
| #29 plans `BOARD_COLUMNS` plus one placement function and `Run.issue`; #28 defers the role-dependent layout to "the roles and permissions feature" | Documented: Studio #29 scope 3-4; #28 scope 2 |
| Actions go "only through the LocalHarnessSource verbs". With no local setup, Studio posts the `@dev-scene` commands through `gh` | Documented: `05-harness-integration.md:142-146` |
| An OS-native confirmation before start, answer and resume: a safety prompt, not a permission. No backend, and no hosted UI in v1 | Documented: `10-recommendation.md:15`, `:19`; `07-recommendation.md:85` |

**Inference.** Studio has no enforcement point of its own. Every action it takes is a harness verb, a file the harness reads, or a GitHub signal the harness's workflows check.

---

## 2. The GitHub primitives, and what they enforce

| Primitive | What it enforces | Plan limits | Source |
|---|---|---|---|
| Repository roles | Triage may "Apply/dismiss labels"; Write may "Create, edit, run, re-run, and cancel GitHub Actions workflows" | Custom roles need Enterprise Cloud | Documented: https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization |
| `workflow_dispatch` | "Write access to the repository is required" | — | Documented: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow |
| `repository_dispatch` | Classic tokens "need the repo scope". The harness's own template says a sender needs Contents write. GitHub "`workflow_dispatch` and `repository_dispatch` events always create workflow runs", **even when sent with `GITHUB_TOKEN`** | — | Documented: https://docs.github.com/en/rest/repos/repos#create-a-repository-dispatch-event; `devscene-trigger.yml:31-32`; https://docs.github.com/en/actions/concepts/security/github_token. The fine-grained and App permission names are not on GitHub's page (**Unverified** there) |
| Repository variables and secrets | Write access is enough to create or update them | — | Documented: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets; https://docs.github.com/en/rest/actions/variables |
| Environments with required reviewers | Up to six reviewers. "A job cannot access environment secrets until one of the required reviewers approves it". *Prevent self-review* is available. Admin bypass is on by default. Approval is given **per job** ("approve or reject jobs awaiting review") | Free, Pro and Team: **public repositories only**. Private repositories need Enterprise | Documented: https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments; https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments |
| Rulesets; push rules | Push rules can block "changes in specified file paths" | Push rules: "available on GitHub Team plans for private repositories", and on internal repositories under Enterprise Cloud. Organisation-wide rulesets: Enterprise | Documented: https://github.blog/changelog/2024-09-10-push-rules-are-now-generally-available-and-updates-to-custom-properties/; https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets. User-owned Pro: **Unverified** |
| Branch protection, CODEOWNERS | Required review before a merge; code owners need write | Private repositories under GitHub Free: **Unverified** here. The protected-branches page states plans only for branch restrictions (public repositories of Free organisations, and all repositories on Team and Enterprise) | Documented: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches; https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners |
| `GITHUB_TOKEN` scopes | 17 permission keys, none for organisation members or teams | — | Documented: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax |
| Edited-workflow route | "Any user with write access to your repository has read access to all secrets". A writer can dispatch an edited workflow from a branch | — | Documented: `docs/team-accounts-research.md` → `### G7` |

**Inference: write access is the trust ceiling.** On GitHub, write access is the ceiling of every control DevScene can add:
- a writer can read the credential through an edited workflow (`docs/remote-execution.md:913`);
- a writer can edit `DEVSCENE_RUN_ACTORS`;
- a writer can pause or stop any run from the Run workflow form (§1.1).

Controls checked by the harness stop honest mistakes and accidental spend, not a hostile writer. Only three things stop that writer: withholding write access, an environment with required reviewers, and push rules on the workflow paths. A rule that lives only in Studio sits one level lower still: it binds only the people who choose to open Studio.

**The `repository_dispatch` exposure, sized.** Reaching the "passes" arm takes a token that can send a dispatch with a sender that is not of type `User`. In practice that means one of two things:
- **a GitHub App installation token with Contents write on the repository.** The template states the Contents write requirement; whether an App token reports the sender as `Bot` is **Inference**;
- **a `GITHUB_TOKEN` with `contents: write` in any workflow of the repository.** GitHub says such a dispatch always creates a run, and the sender would be `github-actions[bot]` (**Inference**).

A personal token reports its owner as a `User` and is held to the list. Every holder of such a token already has write-level power, so this is not an escalation past the trust ceiling. It does widen who sits at that ceiling: a bot account that is **not** on `DEVSCENE_TRIGGER_ALLOWED_BOTS`, or a third-party action in an unrelated workflow that holds `contents: write`, can start a credential-spending run with no list consulted. **Severity, Inference:** moderate for spend, low for confidentiality. One check closes the gap: hold non-`User` dispatch senders to `DEVSCENE_TRIGGER_ALLOWED_BOTS`. That matters to Studio, because a Studio that starts runs as a GitHub App would use exactly this route.

---

## 3. Feature by feature: the enforcement point

**Start routes.** These are the places a run can start. Studio sits on none of them.
1. The trigger label, through `remote-run.sh trigger`.
2. `repository_dispatch` `harness-task`, through `trigger`.
3. The Run workflow form or `gh workflow run … -f action=run`, through the job's `triggering_actor` gate only.
4. A remote drop through the local watcher, `/devscene:branch-prompt` with `execution.target: github-actions`. It dispatches with the operator's `gh` and meets the same gate (`docs/watcher.md:13-16`).
5. A local run from the inbox. No list is read on this route.

| Feature | Enforcement point(s) | Placement S: enforcement or advisory? | Best fit |
|---|---|---|---|
| **Start a run** | Routes 1-5 | **Advisory.** Every route works without Studio | P on G |
| **Approve before start** | Today only route 1 separates requester from approver. Routes 3 and 4 need only list membership; route 2 needs a token; route 5 needs only the machine | **Advisory** | P on G (§5.1 item 2) |
| **Pause, resume, answer, clear** | Comments: `control` with the list. Run workflow form pause: no gate. Local: marker files | **Advisory** | P, with new gates |
| **Stop** | Comment (list); Run workflow form (no gate); branch deletion (no list) | **Advisory** | P on G (write access) |
| **Review round** | `devscene-control.yml`; locally `/devscene:branch-user-review` | **Advisory** | P |
| **Merge approval** | GitHub branch protection, required reviews, CODEOWNERS. The flow never merges | Neither Studio's nor the harness's | G, plan-limited (§2) |
| **Budgets** | Where Claude is called: the job or the watcher (`--max-budget-usd`, `ROADMAP.md:118`), or the provider's workspace limits (`docs/remote-execution.md:911`) | **Cannot be enforced**: a run on Actions spends with no app open | P per run; provider limits for totals |
| **Shared policy across repositories** | Each repository's config and variables; organisation rulesets (Enterprise) | Authoring can be Studio's. Taking effect needs the harness to read the policy | P: the harness reads, Studio authors |
| **Combined analytics** | None; read-only | **Full ownership** | S |
| **Audit export** | Records are produced where state changes | Export: S. Completeness: only the producer can guarantee it | P records + S export |
| **Board layout and roles shown** | None; a view | **Full ownership** | S |

**Inference, the pattern.** Every feature that **changes a run** has its enforcement point in the harness or in GitHub. Every feature that only **reads** has none. Placement S is therefore real enforcement for views, and advisory for anything that acts.

**The local route.** A run with a local target reads no list (§How this was researched). Whoever can write the inbox and hold the credential starts it, and can edit the scripts too. On this route the boundary is ownership of the machine and of the Claude credential. Team control applies only where the run's output meets shared infrastructure: the push and the merge (G). So P's lists bind only runs that execute on Actions (**Inference**).

### 3.1 Security consequence of each placement

| Placement | Who can bypass it | Consequence (Inference unless cited) |
|---|---|---|
| **S** | Anyone with the web UI, `gh`, the CLI or file access to a run copy | Roles become a convention. A developer on the list labels their own Issue, and the "approval" never happens. If the list is set to `*` because "Studio handles roles", every writer spends the credential. S also needs a shared store for role assignments, and Studio has none (§1.2) |
| **H, repository variable** | Any writer can edit it (§2) | The same trust class as today. It binds members who follow the process. Whether variable edits reach the audit log on Free and Team is **Unverified** |
| **H, config file on the default branch** | A writer who can merge to the default branch; with protection and CODEOWNERS, only after a code owner's review | Stronger than a variable: every change is a reviewed commit with history. The harness already takes its trusted config from `origin/<default>` (`docs/github-run-control.md:132`; `docs/remote-execution.md:1009`). It is still below the ceiling |
| **H on the run's own branch** | The run itself, or anyone who can push | Never to be trusted. The job already refuses a branch that changed its own surfaces (`docs/remote-execution.md:1009`) |
| **G** | Admins (bypass is on by default); plan limits | The strongest option where it is available. Unevenly available on private repositories. Below write access it has no granularity except under Enterprise |
| **P** | As H or G, depending on where each signal is stored | H's enforcement with no product words in the harness. Studio is free to name roles and map them |

---

## 4. Weighing H, S, P and G

| Criterion | H | S | P | G |
|---|---|---|---|---|
| Enforced on runs that never touch Studio | On Actions, yes. Local: machine owner only | **No** | On Actions, yes. Local: machine owner only | Yes, where the plan allows |
| Harness stays generic | No: roles and columns in its config | Yes | **Yes**: lists and signals only | Yes |
| Works without Studio (fork 02) | Yes | Team features vanish | Yes | Yes |
| Needs a shared store or a server | No | **Yes**, or a file in the repository, which is H's data under S's name | No | No |
| Private repositories on Free or Team | Yes | Advisory only | Yes | **Partly**: no required reviewers or custom roles |
| Revenue options left open | Paid value only through an EE module in the harness | Any licence for Studio | **Both**: free or paid primitives, and any licence for Studio's authoring and views | None for DevScene |
| Effort | New schema with role semantics | Low code, no enforcement | **Moderate**: per-action lists, plus new gates on pause/stop marker runs and on deletion, plus the dispatch-sender fix, plus actor fields in `--json` | Docs, plus optional `environment:` wiring |

**Approval: is a new primitive needed?** There are two options.

- **(i) No new primitive.** Keep requesters off the start list. Anyone, including people without write access, opens an Issue, and only a listed writer's label starts the run. That is already #28's "Pending approval" example: Studio shows open Issues without the trigger label. The cost: the split holds only on route 1. A requester who is a writer can still start from the Run workflow form only if they are on the list, so keeping them off the list closes routes 3-4 too. Route 2 needs the dispatch-sender fix (§2), and route 5 is the requester's own machine and credential. The harness gains no approval state or vocabulary, which matches #28's "no knowledge of … approvals".
- **(ii) A second signal**, an approval label plus `awaiting_approval`. This lets a person on the start list still need someone else's approval. It is enforceable only where all routes meet, that is, the `open`/`run` gate. That gate would have to tell a fresh start from `github-actions[bot]` continuations (`devscene-run.yml:129-132`). It also adds an approval status to the harness, which contradicts #28's wording.

**Inference.** (i) covers the stated need today, at the cost of the dispatch-sender fix. (ii) is justified only if teams ask for "listed starters still need approval" (Open question 4).

**Inference, overall.** S fails the test the maintainer named: a run started from GitHub never meets the app. H works but brings product words into the harness. G alone is plan-gated on private repositories. **P backed by G signals (PG)** keeps the enforcement, leaves Studio free and uses native gates where a plan has them. It costs more than "small", because today's control routes are not uniformly gated.

---

## 5. The proposed boundary

### 5.1 What the harness must own (enforcement, product-neutral)

1. **Close today's gaps before adding lists.**
   - Hold non-`User` `repository_dispatch` senders to `DEVSCENE_TRIGGER_ALLOWED_BOTS`.
   - Decide whether pause and stop from the Run workflow form, and stops by branch deletion, should stay open to every writer. Spending no credential is a sound reason for a credential guard, but not for a control role.
   - State in the docs which actions are spend-guarded and which are open to writers.
2. **Per-action lists, only if teams need them** (start; control; answer; review). Each defaults to `DEVSCENE_RUN_ACTORS`. A control list needs new gates in the marker runs, since the running job would have to check who dispatched the marker, and in deletion handling. **GitHub teams as entries** would need a token that can read organisation membership. `GITHUB_TOKEN` has no such scope (§2), so that means an App token or a PAT secret, in jobs that today deliberately read no secret (`devscene-trigger.yml:44-48`). Logins first; teams later, if at all.
3. **Approval:** option (i) of §4 now; option (ii) only on evidence. If (ii) ships, it is checked at the gate where all routes meet, not in `trigger` alone, and self-approval is refused by default.
4. **An optional native gate**, an environment named by a variable on the `run` job, for plans that have required reviewers. Approval is per job, and a run is many `run` jobs: continuations, poller resumes and user-review rounds. So each job would wait again, and with *prevent self-review* even the run's own continuation would wait. A name that resolves to an unconfigured environment silently creates an empty one (`docs/team-accounts-research.md:455-465`). **Inference:** this fits only an approve-each-job policy, and a custom protection rule that approves continuations is an untested alternative.
5. **Policy is read from `origin/<default>` or from repository variables, never from the run's branch**, as the job-surface check already does. Doctor reports it, and recommends CODEOWNERS on the policy file.
6. **A per-run budget cap** (`ROADMAP.md:118`). Totals per member and per repository belong to provider workspaces, or to a later aggregate over committed analytics.
7. **Attributable state changes.** Every start, pause, stop, answer and review names its actor. The marker runs and branch deletion should record theirs too.
8. **The status enum and its meaning**, as #28 says.

### 5.2 What Studio may own

- Role names, and the mapping of roles to the harness's lists. Studio writes them as repository variables, or as a reviewed commit to the policy file; the harness reads them.
- Columns, placement and the layout per role. "Pending approval" is an open Issue without the trigger label.
- Approval UX: Studio applies the label through `gh`, as any person could on the web.
- Cross-repository policy authoring and drift; combined analytics; audit export. These are read-side, so their licence is fork 04's question.

### 5.3 The contract

| Kind | Items | Status |
|---|---|---|
| Repository variables | `DEVSCENE_RUN_ACTORS`, `DEVSCENE_TRIGGER_ALLOWED_BOTS`, `DEVSCENE_REMOTE_STOP` | Exist (`docs/remote-execution.md:564-598`) |
| | Per-action lists; optional run environment name | Proposed, conditional |
| Default-branch config | The same lists, for reviewed history; a per-run budget cap | Proposed |
| GitHub signals | Trigger label (exists); approval label (only under option (ii)) | Mixed |
| Statuses | Current enum (`docs/watcher.md:30-41`) | Exists |
| `--json` fields | Studio's asks (`07-recommendation.md:286-298`), plus `issue` (#28), `startedBy`, `pausedBy`, and the effective lists, so Studio can grey out actions | Proposed; the verbs do not exist yet |

**Inference.** When Studio greys out a button, that is a courtesy computed from the harness's lists. The harness's refusal stays the authority.

### 5.4 Against earlier research

- **Agrees** with `docs/studio-manager-edition-research/README.md:59` that budgets and approval rules "must run inside DevScene's CLI". It does not inherit that file's premise that they therefore stay free: the "suite stays free" decision is a lever, not a veto (brief, R4.1-R4.2).
- **On `docs/paid-team-layer-research.md:204-212`:** agrees that enforcement has to sit in the CLI. Whether it is the paid part is not settled by where it runs (fork 04).
- **Agrees with #28** against Studio's `05-harness-integration.md:183` on columns. Status meaning stays the harness's.

---

## Proposed decision

1. **Enforcement of every team feature that changes a run lives in the DevScene harness or in GitHub, never in Studio alone.** This covers start, approve, pause, resume, stop, answer, review and budget caps. Reason: runs start from labels, `repository_dispatch`, the Run workflow form, watcher drops and local inboxes, and none of these passes through Studio (`docs/github-issue-trigger.md:161-171`; `scripts/remote-run.sh:4600-4611`; `devscene-run.yml:515`; `docs/watcher.md:13-16`).
2. **The harness keeps product-neutral primitives:** credential-spend lists, the trigger label as the approval, a per-run budget cap (`ROADMAP.md:118`), actor-named state changes and the status enum. It never names a role or a column. Close two gaps first: non-`User` dispatch senders bypass every list (`remote-run.sh:4600-4611`), and pause and stop from the Run workflow form are open to every writer (`remote-run.sh:3770-3790`, `:3267-3277`). Add per-action lists or a second approval signal only on team evidence.
3. **Policy is read from the default branch or from repository variables, never from a run's branch** (`docs/remote-execution.md:1009`). The docs state the trust ceiling: any writer can get around harness-level controls (`docs/remote-execution.md:913`).
4. **Where enforcement runs is decided here; whether it is free or paid is not.** That is fork 04's question.
5. **Studio owns role names and mappings, approval UX, columns and placement, the layout per role, cross-repository policy authoring, analytics and audit export.** It acts only through harness verbs, GitHub signals and comment commands.
6. **Narrow Studio #28.** Replace "every team feature (roles, permissions, approval flows) are owned by Studio, not by the DevScene harness" with: *"Board columns, card placement, role names, the mapping of roles to permissions, approval UX and team views are owned by Studio. Enforcement (who may start, approve, steer or review a run, and budget caps) stays in the harness as product-neutral actor lists, the trigger label and statuses, so it holds for runs started from GitHub or the CLI with no Studio present. The harness has no knowledge of columns or role names."* Keep #28's §7 row unchanged: the layout per role is deferred to "the roles and permissions feature". Keep the §6 `Run.issue` ask, and add `startedBy`, `pausedBy` and the effective lists. #29 is unaffected.

## Open questions

1. Does a writer's edit of a repository variable reach the audit log on Free and Team? Who could answer: a test on `harness-gate12`.
2. Does a GitHub App installation token's `repository_dispatch` report `sender.type` as `Bot`, and does a `GITHUB_TOKEN` dispatch report `github-actions[bot]`? Who could answer: a test.
3. Should pause and stop from the Run workflow form, and stops by branch deletion, stay open to every writer? Who could answer: the maintainer.
4. Do teams need "listed starters still need approval" (option (ii)), or per-action lists at all? Who could answer: a test with teams; fork 03.
5. Are push rules available on a user-owned private repository under Pro? Are protected branches available on private repositories under Free? Who could answer: GitHub docs or a test.
6. Can a custom deployment protection rule approve a run's own continuations automatically, so that the native gate fits unattended runs? Who could answer: GitHub docs or a test.
7. Where does a per-member budget total live without a shared store? Who could answer: the maintainer, with the run-state record research.

## Fork verdict

The maintainer's lean holds for what Studio shows and names. It does not hold for what Studio would enforce. Every team feature that changes a run is enforced in the harness or in GitHub, because runs start from labels, dispatches, the Run workflow form and local inboxes with no desktop app involved; a permission that lives only in Studio is advisory UI. The harness already has a credential-spend guard, an approval (the trigger label), kill switches and actor-named records with no product vocabulary. So P backed by GitHub signals extends what exists today. It is not a new direction. That extension starts with closing two gaps: an App's `repository_dispatch` bypasses every list, and pause and stop are open to every writer from the Run workflow form. #28 should be narrowed to "Studio owns roles as names and mappings, approval UX, columns and team views; the harness keeps product-neutral enforcement". Whether that enforcement is free or paid is a licence question this fork does not settle. Confidence: high on where enforcement points sit, because it rests on traced code and GitHub's docs. Medium on which primitives teams actually need beyond today's label approval.

## Review response

- Must Fix 1: applied. I confirmed it at `remote-run.sh:4600-4611` and `devscene-trigger.yml:26-32`, `:107-108`. Added the dispatch row and five start routes. §2 now sizes the severity: the path needs a non-`User` sender, so an App installation token with Contents write, or a `GITHUB_TOKEN` with `contents: write`; classic tokens need `repo`, and `repository_dispatch` "always" creates runs. Approval is recast as option (i) or (ii), with (ii) checked where all routes meet.
- Must Fix 2: applied. I confirmed it at `remote-execution.md:314`, `devscene-run.yml` job `if:` lines, `remote-run.sh:3770-3790`, `:3267-3277` and `github-run-control.md:449`. The list is now described as a spend guard, the ungated control routes are listed, and the effort is raised to "moderate".
- Should Fix 1: applied. The watcher has 0 matches for the list; added a local-route paragraph and changed the §4 row.
- Should Fix 2: applied. §4 now weighs (i) against (ii), and Open question 4 is tied to it.
- Should Fix 3: applied. `GITHUB_TOKEN` has 17 keys and none for members; the cost is in §5.1 item 2.
- Should Fix 4: applied. Used `team-accounts-research.md:455-465` and the push-rules changelog.
- Should Fix 5: applied. Approval is per job (review-deployments page); §5.1 item 4 states the consequence.
- Should Fix 6: applied. Free versus paid is left to fork 04.
- Should Fix 7: applied in part. The plan limit under Free is marked Unverified, because the page states plans only for branch restrictions.
- Should Fix 8: applied.
- Nice to Have 1, 2, 4 and 5: applied. Nice to Have 3: applied in part. Low-value rows are cut, but the new routes add length, so the file stays above 4,000 words.
