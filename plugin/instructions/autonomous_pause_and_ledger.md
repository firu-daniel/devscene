# Autonomous pause/resume + flow-progress ledger (canonical, single source of truth)

This file states the flow-progress ledger and the pause/resume protocol of the autonomous forks. Supervised and semi-autonomous flows use neither.

---

## Resolved values

The `<…>` names that resolve from outside this file are declared here.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in — in an autonomous run, the **run copy**, not the main checkout. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to, the ledger and the four pause sentinels included. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the project-command wrapper scripts and the outer-loop scripts live in. `commit-on-branch.sh` and `push-branch.sh` are both invoked as the main checkout's copy, `<MAIN_REPO>/<scripts_dir>/…`. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |

---

## 1. Flow-progress ledger

### 1.1 File
`<state_dir>/flow_progress/<branch>_progress.md`, in the run copy. **Committed & pushed.**

### 1.2 Two levels — do not conflate
The ledger says **which phase** the run is in. The phase's detail index — the story index's
`## Phase 2 Readiness`, a review's findings index, the UI-test index, the docs phase's target list — says
**which item within the phase**.

Flip an entry `[x]` **only after** its phase reached an outcome the entry names, never merely because the
phase ended:
- **A review's `*g` entry** — its index is committed by the phase's closing commit, whatever the verdict.
- **Each engine's closing entries before its terminal one** — `Dd`, `Ds`, `Do`, `Dc` before `D`, and `R5d`,
  `R5s`, `R5o`, `R5c` before `R5` — the step wrote and committed its artifact, had nothing to write, or failed
  and logged why. A failed one is resolved: it never blocks the run
  and is never retried, on a resume included.
- **Every other entry** — its detail checklist is fully `[x]` **and** its artifact is committed where the phase
  produces one, or the phase reached another outcome the entry names, such as `no_ui`.

A flip that carries an artifact lands **in** the commit of the phase's last artifact. A phase whose closing
step writes nothing flips alone.

### 1.3 Templates (fixed — the driving fork lays this down verbatim, substituting `<branch>`)

**Task engine** (`/devscene:branch-start-plan-autonomous`):
```markdown
# Flow progress — <branch>   (engine: task)

## Run mode
- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)

## Planning
- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)
- [ ] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui
- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)

## Implementation
- [ ] A.      Tasks implemented (story-index readiness all [x])
- [ ] A1.5g.  Branch parity review resolved (index committed, with or without findings)
- [ ] A1.5f.  Parity findings fixed (findings index all [x], or listing none)
- [ ] A2g.    Branch architecture review resolved (index committed, with or without findings)
- [ ] A2f.    Architecture findings fixed (findings index all [x], or listing none)
- [ ] Bg.     Branch review generated & committed
- [ ] Bm.     Review-plan meta-review PASS (B.2)
- [ ] C.      Code-review findings fixed
- [ ] C2g.    Skeptic review resolved (index committed, with or without findings)
- [ ] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)
- [ ] C2f.    Skeptic findings fixed (findings index all [x], or listing none)
- [ ] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] G.      Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] Ds.     Branch statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] Do.     Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] D.      Run complete (completion check passed; the Done summary follows)
```

**User-review engine** (`/devscene:branch-start-user-review-fix-autonomous`), re-seeded per round `<n>`:
```markdown
# Flow progress — <branch>   (engine: user_review, round <n>)

## Run mode
- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)

## Fix planning
- [ ] R0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)
- [ ] R2. Fix plan + source review committed
## Fixing
- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])
- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)
- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] R5. Round complete (completion check passed; the Done summary follows)
```

An existing ledger may hold lines these templates do not write; act on none of them.

**The screening record.** `P0` and `R0` each carry, under the entry, one indented line per screened file:
`  - screened: <repo-relative path> sha256=<64 lowercase hex>`. Write that exact form. These lines are not
entries.

**The three markers.** Every phase entry carries exactly one of:
- `[ ]` — **not yet done.** The first one is the resume point (§1.7).
- `[x]` — **done**, on §1.2's terms: the phase reached an admissible outcome. It does not say which one; read
  that from the branch.
- `[-]` — **skipped before the run began**; no artifact is owed. Set it only when the ledger is created or
  re-seeded (§1.4), from a `phases.*` flag that is `false` or from the launch prompt's headless-run exclusion.

Only `A1.5g`, `A1.5f`, `P2`, `E`, `Dd`, `RU`, `R4` and `R5d` may carry `[-]`; no other entry may.

Which switch reaches which entry:
1. `phases.parity` → `A1.5g`, `A1.5f`.
2. `phases.qa` → `P2` and `E` in the task-engine template, and `RU` and `R4` in the user-review-engine one.
3. `remote-skipped: qa` → `E` and `R4` only, **never `P2` or `RU`**: the UI-test plan is what a later QA run from a
   terminal executes, so a headless run still runs the `P2` loop, a headless round still updates the plan, and
   each flips its entry `[x]`.
4. `phases.docs` → `Dd` in the task-engine template, and `R5d` in the user-review-engine one.

`P1` and `R1` still flip `[x]` when `phases.parity` is `false`: a gate passed by exclusion counts as passed.

`no_ui`, a `phases.*` flag and the headless-run exclusion each take their own wording in the Done summary.

**The `## Run mode` block.** Its lines are not entries.
- Write both data lines even when nothing is excluded: every `phases.*` value, `false` included, and
  `remote-skipped: none`.
- `remote-skipped:` carries `devscene.config.json` → `phases` keys, today only `qa`, never entry ids such as
  `E` or `R4`. Treat a missing line as `none`.
- Leave a `- graph-hash:` line as it is, and never write one.

**What the review entries assert.**
- `*g` — the review's index is committed, whatever the verdict, read as
  `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review` states. A review committed
  before a review-question park leaves its entry (`Bg`, `C2g`) `[ ]`, so §1.7 re-enters the phase, where
  `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` →
  `## Review questions — every one parks` → **A resumed session.** decides between the answer re-dispatch and a
  fresh generation.
- `Bm` — the committed review passed its meta-review.
- `C2m` — the same for the skeptic review, or not owed because C2.1 returned `PASS`.

While a meta-review loop runs, neither `*g` nor `*m` is `[x]`. After its `PASS` both flip, `*g` first, with the
review's commit.

### 1.4 Creation
**Task engine — the planner fork's Setup creates the ledger once per branch.** If
`<state_dir>/flow_progress/<branch>_progress.md` already exists, read it: never recreate or reset it, and keep
its recorded `## Run mode` block, which governs the branch from its creation on. Otherwise read
`devscene.config.json` and the launch prompt first, then in **one write**:
- write the `## Run mode` block: on the `phases:` line the flags from `devscene.config.json`, on the
  `remote-skipped:` line the phase ids the launch prompt's headless-run clause excludes, or `none` when it
  carries no such clause;
- seed `[-]` each entry §1.3's switch list reaches from that block — `E`, never `P2`, when the
  `remote-skipped:` line names `qa` — and every other entry `[ ]`, except `P0` (**The screen entry.** below).

When the run driver made the ledger, it already exists. Its `P0` may still be `[ ]`, in which case a passed
screen flips it (**A later launch** below).

**User-review engine — the fix-plan fork's Setup creates or re-seeds the ledger per round.** Compare the
existing ledger's header round with the **active round** (the latest `<branch>_review[_<n>].md`):
- header round **==** active round → **resume**: read it, do not reset it, and leave its `## Run mode` block
  as it is;
- **older** header round → **re-seed**: overwrite it from the template with the new round number;
- no ledger → **create** it from the template with the active round.

**A round the run driver started** (`${CLAUDE_PLUGIN_ROOT}/commands/branch-start-user-review-fix-autonomous.md` →
`## Steps`): the ledger is already the active round's, and the fix plan is already written, reviewed,
committed and implemented, so `R1`, `R2` and `R3` are `[x]`, and `RU` is `[x]`, or `[-]` with `phases.qa`
`false`: never flip any of them. `RG` is `[x]` when the round's Run gates passed in the driver's drive;
otherwise it is `[ ]`, and the session's own Phase G flips it. `R5s` is `[x]` when the driver updated the
round's statistics; otherwise it is `[ ]`, and the session's own Phase D flips it. `R5o` is `[x]` when the
driver wrote the round's closing observations; otherwise it is `[ ]`, and the session's own Phase D flips it.
`R5c` is `[x]` when the driver ran the round's clarification-digest step; otherwise it is `[ ]`, and the
session's own Phase D flips it. Read the ledger, create, re-seed and screen nothing, and resume by §1.7.

⚠️ Never skip the round comparison: without it a round-≥2 run reads the previous round's all-`[x]` ledger and
§1.7 skips the entire fix cycle, **silently voiding the round**.

A create and a re-seed each write, in one write, the `## Run mode` block — the `phases:` line from
`devscene.config.json`, the `remote-skipped:` line from **that round's** own launch prompt, never from the
ledger being replaced — and seed the entries: `RU` and `R4` each `[-]` when `phases.qa` is `false`, `R4` also
`[-]` when the `remote-skipped:` line names `qa`, `R5d` `[-]` when `phases.docs` is `false`, and every other
entry from `R1` on `[ ]`.

**Tie-break.** Each phase's **`Skip this phase unless …`** gate re-reads the **live `devscene.config.json`** on
every entry, while the ledger keeps the markers it was seeded with. **Changing a `phases.*` value mid-branch
therefore means editing the live file, the recorded `phases:` line and the markers it seeded in one act — all
three, or none.** A fork never re-seeds a ledger for such an edit and never reconciles a disagreement silently:
§1.8 escalates it.

**The screen entry.** Run the screen (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md`) before
every creation, re-seed and resume, except on a round the run driver started (above). It hands the owning fork
its `SAFE` `(path, sha)` pairs.
- **Task engine:** the creation write lays `P0` down `[x]` with one §1.3 record line per pair.
- **User-review engine:** the create and re-seed writes lay `R0` down `[x]` with this session's pairs **plus
  every `screened:` line of the ledger being replaced**, whether it sat under `P0` or an earlier `R0`.
- **A later launch** whose screen passed files not yet recorded appends their lines under the entry as a
  flip (§1.5). On a ledger with no `P0` / `R0` line, that flip first inserts the entry `[x]` as the first
  line of its section. A launch whose screen passed and that finds its engine's `P0` or `R0` `[ ]` flips it to
  `[x]` in that same edit, whether or not it appends a line.
- **A launch whose screen parks** writes nothing to the ledger.

Commit every creation and re-seed at once with §1.6's creation call. A same-round resume commits nothing.

### 1.5 Who flips
The **driving fork** flips only its own entries, at the flip points its own overrides name:

| Fork | Entries |
|---|---|
| planner | `P0`, `P1–P3` |
| orchestrator | `A–D`, `G`, `Dd`, `Ds`, `Do` and `Dc` included |
| fix-plan fork | `R0`, `R1–R2` |
| fixes fork | `R3–R5`, `RU`, `RG`, `R5d`, `R5s`, `R5o` and `R5c` included |

The run driver flips `Dd`, `Ds`, `Do` and `Dc` when it ran those steps, writes `R0` when it started the round,
flips `R1` and `R2` when it planned the round's fixes, flips `R3` when it implemented them, and flips `RU`
when it updated the round's UI-test plan, flips `RG` when the round's Run gates passed in its drive, flips
`R5s` when it updated the round's branch statistics, flips `R5o` when it wrote the round's closing
observations, and flips `R5c` when it ran the round's clarification-digest step. **Sub-agents
never touch the ledger.**

`P0` and `R0` never go back to `[ ]`: a later file that parks stops the run at the screen instead.

`[-]` is **not** a flip: the creating fork sets it at creation or re-seed (§1.4), and the entry is then
resolved. No fork flips a `[-]` entry, in either direction.

**Never write `[x]` over an entry whose phase never ran** — not for a `phases.*` flag that is `false`, not for
an execution-environment exclusion, and not for an entry found still `[ ]` at the end of a run. Leave it
`[ ]`. An entry that should have been `[-]` and was seeded `[ ]` is corrected by fixing the **seeding**, as
§1.8's remedy states, never by flipping it. A closing step that failed did run, so its `[x]` is §1.2's outcome.

### 1.6 How to flip / create — direct `commit-on-branch.sh`, never a bare `git commit`
A flip takes one of two forms, chosen by §1.2:
- **Ride-on** — the phase's last artifact commit carries the flip, and the ledger is not edited by hand:
  `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact <kind> … --flip <entry-id> --push`,
  or a `--unit` call with `--flip <entry-id>`.
- **Flip-alone** — a phase whose closing step writes nothing: **Edit the ledger file, then issue
  `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push`**.

Of either engine's closing steps, one that commits an artifact rides on that commit. A step that wrote
nothing or whose commit was refused flips alone, and so does every docs entry a fork flips (`Dd`, `R5d`),
because the docs phase's commits are its own. `R5` rides on the commit of the round's run summary section.

For the initial creation and a re-seed, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger --push`.

Call each wrapper once, alone. **Once, alone** means
its own Bash call holding that one command and nothing else — no `cd`, `;`, `&&`, `||`, pipe, `echo "exit $?"`,
`$(…)` or shell variable before or after it. Name `<MAIN_REPO>`'s copy, never the run copy's own, which runs
inside the sandbox and cannot move the branch.
Spell the command literally — `<MAIN_REPO>`,
`<repo_root>` and `<entry-id>` each as the text it resolves to, with no `$` anywhere
in the command. A call carrying a shell expansion is
refused. `<entry-id>` matches `[A-Za-z0-9.]+`.

The wrapper fixes the ledger path and the subject, so the call names neither, and adds no trailer and no
`--no-verify`: a ride-on flip lands under its carrying commit's subject,
and a flip-alone as `chore: Flow progress <entry-id> for <branch>`
(e.g. `chore: Flow progress A1.5f for <branch>`; for creation, `chore: Add flow-progress ledger for
<branch>`).

Read the call by its exit. A failing call prints `error: <line>`:
- **0** — committed. An `index_sync: failed — …` line beside it is still a landed commit.
- **1** — a refusal or a git failure.
- **2** — protected branch.
- **3** — nothing to commit.
- **4** — the branch moved or its ref could not be locked: nothing committed, and the same call may be issued
  again.
- **5** — `--require-work` found no work file: nothing committed.

**Idempotency:** a flip or ride-on call issued again after its commit landed prints `error: nothing to commit`,
exits **3**, commits nothing and still pushes. That is not a failure: every flip is safe to re-run on a
resumed run.

`--flip` is refused with exit 1 before anything is ticked, a refusal no re-run lifts: on a `[-]` entry, on an entry the ledger does not
name, and on a `task` / `review_item` unit whose readiness index keeps another `[ ]`. Any other refused flip
has **not landed**: issue it again as a plain single-statement command.

A ride-on call's `ledger_flipped:` line names the ledger line it ticked — or
`already-[x]: <line> — not flipped by this call`, which needs no action, or `none` without `--flip`.

`--push` runs after exit 0 or exit 3 and never after a refusal. Its `pushed:` line never undoes the commit, and
none of its values stops the flow:
- `yes`, or `no` (no `--push`).
- `failed` — transient and non-blocking.
- `gone` — the remote deleted the branch, which no later push re-creates.
- `refused` — the push guard refused the commits to send. Do nothing about it: its record fails the run
  through the watcher.

**A landed commit is never repaired**, whatever is wrong with it —
`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` step 5 states the rule, which binds
every flip, creation and artifact commit that cites this section. Halt and hand off through the flow's
`<escalate>` binding, naming the commit and what is wrong with it.

### 1.7 Resume-from-ledger (every fork, on every (re-)entry)
1. Read `<state_dir>/flow_progress/<branch>_progress.md`.
2. The **first `[ ]` phase entry** is the resume point. A `[-]` entry is never the resume point.
3. **Skip every `[x]` and every `[-]` phase** — no reviewer re-dispatch, no review regeneration, no
   re-commit. This holds step by step inside either engine's closing phase: start at its first `[ ]` closing
   entry and run no resolved step again.
4. Within the resume-point phase, resume at the first `[ ]` item of the phase's **detail index**.
   - **A review phase** resumes from its ledger mark and its index's `[ ]` entries, never from a file's
     existence: regenerate an index on disk whose `*g` is still `[ ]`, unless an answered review question is
     pending for it (§1.3).
   - **`P1` and `P2`** have no detail index: the planning walker's saved walk gives the position, as
     `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` →
     `## Override 2 — resumability` applies it. Where the walk and this ledger disagree, this ledger wins.
   - **`RU`** has no detail index: a resume that finds it `[ ]` dispatches the UI-test plan writer again.
   - **A planning loop whose entry is `[ ]`**, with its draft on disk and no usable walk, is reviewed again,
     never skipped, whether or not that draft is committed: `P1` / `R1` is the only signal that a planning loop
     converged. Take the within-round position from the walker's `start`, which reads the round files and
     starts the loop counter at 0 (task plan), or from the fork's own rule (fix plan). Where neither gives one,
     dispatch the round's whole set of due reviewers.
5. Read `PAUSE_PROGRESS.md` (§2) only as a **hint**: the ledger is authoritative. A clarification resume
   consumes its answered pairs as `Override 2(a)` states, and this ledger still says which phase to be in.

**The Run gates entries.** `G` and `RG` have no detail index: within that phase the resume point is the
phase's own derivation, `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` →
`## Phase G — Run gates` → `### G.0 Resolve the round`. An older ledger may carry no `G.` / `RG.` line: a
resume whose first `[ ]` entry is `D.` / `R5.` on such a ledger runs Phase G before Phase D and records no flip
for it. §1.8 reads only the entries present.

### 1.8 Completion check — no Done summary over an unresolved ledger
Verify that the ledger is fully resolved **before** flipping the terminal entry:

- **When.** Once per run, at Phase D, **after** every other Phase-D step that writes an artifact (the branch
  statistics, the phase's dispatch-additions record, the improvement-observations write, and the
  clarification-digest write) and **before** the terminal entry's flip, with only the round's run summary
  section, in the user-review engine, written between the two. In the task engine that is
  when `D` is the only Phase D entry still `[ ]`, and the check covers `Dd`, `Ds`, `Do` and `Dc` with every
  other entry. In the user-review engine that is when `R5` is the only closing entry still `[ ]`, and the check
  covers `R5d`, `R5s`, `R5o` and `R5c` with every other entry of the round.
- **What is read.** The committed ledger, whole — both checklist sections and the `## Run mode` block's
  `phases:` line — and the live `devscene.config.json`.
- **The predicate.** Every phase entry **other than the terminal entry itself** is `[x]` or `[-]`, **and**
  the recorded `phases:` line matches the live `devscene.config.json`.
- **Pass.** Flip the terminal entry as the driving fork's override states, alone or on the run summary
  section's commit, and continue to the Done summary.
- **Fail — any other entry still `[ ]`, or a `phases:` disagreement.** Do **not** flip the terminal entry and
  do **not** emit the Done summary. Halt and hand off through the flow's `<escalate>` binding, at the halt
  site its core states in `## Stop conditions (halt and do NOT continue)`, naming every unresolved entry id
  and the phase each one names. On a disagreement, name the entry ids the edited flags gate in the same way.
  This halt is **unconditional**: the ask-vs-assume policy does not apply to it, and there is no
  assume-and-proceed arm.

**The remedy the hand-off must carry.** List these four dispositions over the entry ids named. The
**operator** picks one; the fork picks none:
1. The phase did not run and is owed: re-enter and run it.
2. The phase was switched off before the run began but its marker was never seeded: correct the recorded block
   and the markers it seeds, as §1.4's **Tie-break** prescribes, then resume.
3. A `phases.*` value was edited mid-branch: restore the recorded `phases:` line and its markers, or re-seed
   the ledger deliberately.
4. The entry is stale for another reason the operator names.

**The fork never edits a marker to clear its own check.**

---

## 2. Pause/resume protocol

### 2.0 The four pause triggers — one protocol, four ways in
An operator pause, a usage limit and a remote job's time budget each reach the run as `<state_dir>/PAUSE`, in a
remote job too: honour it by §2.2. A sustained API overload is the one pause the run raises itself, by §2.5.

### 2.1 Files — FLAT under `<state_dir>/`, machine-local (never commit them)
| File | Role | Written by | Removed by |
|---|---|---|---|
| `<state_dir>/PAUSE` | **request**: pause this run | the operator or the watcher | the watcher, on resume |
| `<state_dir>/PAUSE_PROGRESS.md` | append-only pause note | the driving fork | never the fork |
| `<state_dir>/PAUSE_ACK` | **ack**: the run did pause | the driving fork, on a §2.2 or §2.5 pause | the watcher, on resume |
| `<state_dir>/RESUME` | **trigger**: resume this run | the operator or the watcher | the watcher, on resume |

Never commit any of the four, and never create a `<state_dir>/pause/` directory.

### 2.2 Honoring a PAUSE (driving fork, folded into the safety contract)
Before every Agent dispatch, **immediately after** the safety contract's `<state_dir>/STOP` check:

1. `ls <state_dir>/PAUSE` — if **absent**, continue normally.
2. If **present**, run the **bare** command `git status --porcelain` — no `-C`, which is refused, and no pipe,
   which hides lines you need — and read its output yourself. If every line begins with `??`, or there is no
   output, the **tracked** tree is clean. Any other line is a tracked change. Then take the first arm that
   applies:
   - **Planning artifacts only (the two plan-writing forks)** — the driving fork is a plan-writing fork, and
     every line not beginning with `??` names a path inside the planning path set the fork names:
     1. Commit the round so far, untracked planning artifacts included, with
        `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact <the fork's partial kind> <the fork's round flags> --push`,
        the round flags carrying the round of the dispatch the pause interrupts — for a set, the set's round.
        Spell and issue the call as §1.6 states. It names no path. Exit 3 (nothing to commit) is normal and
        still pushes.
     2. Honour the pause now, as **Clean-tracked** below states.

     A tracked change outside the fork's planning path set makes the tree **Dirty-tracked**.
   - **Dirty-tracked** (a unit is between an implementer and its commit call): do **NOT** pause yet. Let the
     loop proceed through the next commit that cleans the tree, and honour the pause at the checkpoint after it.
   - **Clean-tracked**: honour the pause now —
     a. Append an entry to `<state_dir>/PAUSE_PROGRESS.md`: a timestamp, the current phase (from the ledger),
        the active detail-index state, and the exact next step. **Append, never overwrite**: use the `Write`
        tool (Read the existing file, if any, then Write back its content plus the new entry) or
        `echo "<entry>" >> <state_dir>/PAUSE_PROGRESS.md`.
     b. Create `<state_dir>/PAUSE_ACK` with the `Write` tool (an empty/one-char file) or
        `echo "" > <state_dir>/PAUSE_ACK`. **Never use `touch`**: it is refused.
     c. Emit a one-line `PAUSED: <branch> — <phase>` to the run log (ordinary assistant output — no shell).
     d. **End the session.** Do NOT spin, poll, sleep, or re-dispatch.

**A round's set.** A plan-writing fork whose next action is a set of gate dispatches runs this check
once, before the set's first dispatch, never between two of them. A PAUSE placed while a set is out waits
for every dispatch of the set to return. Honour it at the join: record every return, take the round's result,
land the fork's per-round commit, and pause at the check before the next dispatch, where the **Planning
artifacts only** commit exits 3. `<n>` / `<k>` is the set's round.

Never delete `<state_dir>/PAUSE`, and never call `rm`: it is refused, and the watcher removes the file.

### 2.3 Resuming
The re-entered fork reads `PAUSE_PROGRESS.md` as a hint and resumes by §1.7. When the launch prompt says there is
no pause note, it resumes from §1.7 alone.

- **A planning fork** continues at the interrupted dispatch, or, after a pause at a set's join (§2.2 **A round's
  set.**), at the step the join led to: the writer's revision after a `FAIL` round; after a `PASS` round, the
  loop's next step past convergence (the task-plan loop's UI-test writer, the fix-plan loop's hand-off).
- **After a §2.5 pause** the tree may hold a unit's uncommitted edits. Do not reconcile them: the unit is still
  `[ ]` in its detail index, so re-run it through the normal loop, which supersedes them.

### 2.4 Why `PAUSE_ACK` is separate from `PAUSE`
Write `PAUSE_ACK` only when you pause. It is what records the run as paused; a run that finishes never writes it.

### 2.5 Self-pause on sustained API overload (no `PAUSE` request involved)

**Trigger.** An Agent dispatch died on an API-infrastructure error rather than on anything the sub-agent did —
the run log shows `Agent terminated early due to an API error: API Error: 529 Overloaded` (likewise `500`,
`503`, or `overloaded_error`). The dispatch never ran: it is **not** a reviewer `FAIL`, advances **no** `>= 5`
iteration cap, and does **not** mean the unit is broken.

**Retry budget — three attempts, ≤60 s of in-turn waiting, then pause.**
1. Attempt 1 fails → re-dispatch **immediately** (same unit, same prompt).
2. Attempt 2 fails → **one** bounded backoff of **at most 60 s**, then re-dispatch.
3. Attempt 3 fails → **self-pause** (below). Do not attempt a fourth.

Each re-dispatch re-runs the full safety contract (STOP + PAUSE checks, `.dispatch_counter` increment) and
counts against `MAX_TOTAL_DISPATCHES` like any other dispatch.

Never schedule a `Monitor`, sleep for minutes or end the turn meaning to continue: only `PAUSE_ACK` and ending the
session survive an outage.

**Action:**
   0. **Planning artifacts only** — a plan-writing fork first commits and pushes the round so far exactly as
      §2.2's bullet of that name states, with `<n>` / `<k>` the round of the dispatch that died. A tracked
      change outside the fork's planning path set skips this commit, and the self-pause still proceeds.

      Where some dispatches of a set returned and others died, record the returned verdicts first: their round
      files stand and this step commits them. Re-dispatch the dead gates alone, as one set; the three-attempt
      budget counts consecutive failures of that re-dispatch. A resume dispatches the gates still pending — or,
      in a fork whose own resume restarts the whole round, the whole set, each gate replacing its own round file.
   a. Append an entry to `<state_dir>/PAUSE_PROGRESS.md` as §2.2a states, adding **the reason** (`API overload — 3
      consecutive dispatch failures`), **the exact dispatch** that could not be placed (its heartbeat label and
      `#<n>`), and **the tracked-tree state** (**Dirty-tracked tree.** below).
   b. Write `<state_dir>/PAUSE_ACK` as §2.2b states, **never** with `touch`.
   c. Emit `PAUSED: <branch> — <phase> (API overload)` to the run log. The `(API overload)` suffix tells
      this pause apart from the others in the notification's log tail.
   d. **End the session**, exactly as §2.2d.

**Dirty-tracked tree.** Unlike §2.2, self-pause **regardless of tree state**: the commit that would clean the tree
waits on a dispatch that fails too. Record every non-`??` path from the bare `git status --porcelain` in the pause
note.

**A lost sub-agent result is re-earned, never trusted from the note.** When the pause lands before the commit
call that closes a unit whose sub-agent had already returned a verdict (a `qa-tester` PASS, a reviewer verdict),
record the verdict in the pause note as a hint only and leave the index box `[ ]`. The resumed run earns it
again.

---

## 3. Interaction with the clean-tree invariant + hard boundary
- **Not dispatches.** Ledger flips and creation are Bash calls and count against no fork's `MAX_TOTAL_DISPATCHES`.
- **Protected-branch boundary.** The flow never pushes to a protected branch, never merges and never opens a pull
  request.
