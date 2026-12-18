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
| `<protected_branches>` | config value | `protectedBranches` — the branches the commit wrapper and the `git-commit-branch-guard.sh` hook refuse to commit or push to, and the set the guard quotes back in its refusal message (§1.6). The effective set is these together with the branch `defaultBranch` names. |
| `<worktree_glob>` | derived at runtime | The **parent directory of `<repo_root>`** (the work root) joined to the configured `projectName` stem and a `-*` suffix — the sibling pattern an autonomous run's run copies match, and the pattern the generated permission profile is materialized with. It is **absolute**, so a permission rule written over it takes one leading slash of its own — `Edit(/<worktree_glob>/**)`, two slashes in the rendered rule, never three; §2.2 sub-step (a) states that rule where it is used. |

---

## 1. Flow-progress ledger

### 1.1 File
`<state_dir>/flow_progress/<branch>_progress.md`, in the run copy. **Committed & pushed.**

### 1.2 Two levels — do not conflate
The ledger says **which phase** the run is in. The phase's detail index — the story index's
`## Phase 2 Readiness`, a review's findings index, the UI-test index — says **which item within the phase**.

Flip an entry `[x]` **only after** its phase reached an outcome the entry names, never merely because the
phase ended:
- **A review's `*g` entry** — its index is committed by the phase's closing commit, whatever the verdict.
- **The task engine's Phase D entries before `D`** (`Dd`, `Ds`, `Do`, `Dc`) — the step wrote and committed its
  artifact, had nothing to write, or failed and logged why. A failed one is resolved: it never blocks the run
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
- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui / no-op augment)
- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] R5. Post-user-review statistics committed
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

Only `A1.5g`, `A1.5f`, `P2`, `E`, `Dd` and `R4` may carry `[-]`; no other entry may.

Which switch reaches which entry:
1. `phases.parity` → `A1.5g`, `A1.5f`.
2. `phases.qa` → `P2` and `E` in the task-engine template, and `R4` in the user-review-engine one.
3. `remote-skipped: qa` → `E` and `R4` only, **never `P2`**: the UI-test plan is what a later QA run from a terminal
   executes, so in a headless run the `P2` loop still runs and flips `[x]`.
4. `phases.docs` → `Dd` in the task-engine template, and nothing in the user-review-engine one, whose docs
   phase has no entry of its own.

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

⚠️ Never skip the round comparison: without it a round-≥2 run reads the previous round's all-`[x]` ledger and
§1.7 skips the entire fix cycle, **silently voiding the round**.

A create and a re-seed each write, in one write, the `## Run mode` block — the `phases:` line from
`devscene.config.json`, the `remote-skipped:` line from **that round's** own launch prompt, never from the
ledger being replaced — with `R1–R5` and `RG` `[ ]`, except that `R4` is seeded `[-]` when `phases.qa` is
`false` or the `remote-skipped:` line names `qa`.

**Tie-break.** Each phase's **`Skip this phase unless …`** gate re-reads the **live `devscene.config.json`** on
every entry, while the ledger keeps the markers it was seeded with. **Changing a `phases.*` value mid-branch
therefore means editing the live file, the recorded `phases:` line and the markers it seeded in one act — all
three, or none.** A fork never re-seeds a ledger for such an edit and never reconciles a disagreement silently:
§1.8 escalates it.

**The screen entry.** Run the screen (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md`) before
every creation, re-seed and resume. It hands the owning fork its `SAFE` `(path, sha)` pairs.
- **Task engine:** the creation write lays `P0` down `[x]` with one §1.3 record line per pair.
- **User-review engine:** the create and re-seed writes lay `R0` down `[x]` with this session's pairs **plus
  every `screened:` line of the ledger being replaced**, whether it sat under `P0` or an earlier `R0`.
- **A later launch** whose screen passed files not yet recorded appends their lines under the entry as a
  flip (§1.5). On a ledger with no `P0` / `R0` line, that flip first inserts the entry `[x]` as the first
  line of its section. A task-engine launch whose screen passed and that finds `P0` `[ ]` flips it to `[x]`
  in that same edit, whether or not it appends a line.
- **A launch whose screen parks** writes nothing to the ledger.

Commit every creation and re-seed at once with §1.6's creation call. A same-round resume commits nothing.

### 1.5 Who flips
The **driving fork** flips only its own entries, at the flip points its own overrides name:

| Fork | Entries |
|---|---|
| planner | `P0`, `P1–P3` |
| orchestrator | `A–D`, `G`, `Dd`, `Ds`, `Do` and `Dc` included |
| fix-plan fork | `R0`, `R1–R2` |
| fixes fork | `R3–R5`, `RG` included |

The run driver flips `Ds`, `Do` and `Dc` when it ran those steps. **Sub-agents never touch the ledger.**

`P0` and `R0` never go back to `[ ]`: a later file that parks stops the run at the screen instead.

`[-]` is **not** a flip: the creating fork sets it at creation or re-seed (§1.4), and the entry is then
resolved. No fork flips a `[-]` entry, in either direction.

**Never write `[x]` over an entry whose phase never ran** — not for a `phases.*` flag that is `false`, not for
an execution-environment exclusion, and not for an entry found still `[ ]` at the end of a run. Leave it
`[ ]`. An entry that should have been `[-]` and was seeded `[ ]` is corrected by fixing the **seeding**, as
§1.8's remedy states, never by flipping it. A Phase D step that failed did run, so its `[x]` is §1.2's outcome.

### 1.6 How to flip / create — direct `commit-on-branch.sh`, never a bare `git commit`
A flip takes one of two forms, chosen by §1.2:
- **Ride-on** — the phase's last artifact commit carries the flip, and the ledger is not edited by hand:
  `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact <kind> … --flip <entry-id> --push`,
  or a `--unit` call with `--flip <entry-id>`.
- **Flip-alone** — a phase whose closing step writes nothing: **Edit the ledger file, then issue
  `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push`**.

Of the task engine's Phase D steps, one that commits an artifact rides on that commit. A step that wrote
nothing or whose commit was refused flips alone, and so does `Dd` always, because the docs phase's commits are
its own.

For the initial creation and a re-seed, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger --push`.

Call each wrapper once, alone. **Once, alone** means
its own Bash call holding that one command and nothing else — no `cd`, `;`, `&&`, `||`, pipe, `echo "exit $?"`,
`$(…)` or shell variable before or after it. Name `<MAIN_REPO>`'s copy, never the run copy's own, which runs
inside the sandbox and cannot move the branch.
Spell the command literally — `<MAIN_REPO>`,
`<repo_root>` and `<entry-id>` each as the text it resolves to, with no `$` anywhere
in the command: never `"$REPO_ROOT"`, `${branch}` or any other variable. A call carrying a shell expansion is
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
   re-commit. This holds step by step inside the task engine's Phase D: start at its first `[ ]` entry and run
   no resolved step again.
4. Within the resume-point phase, resume at the first `[ ]` item of the phase's **detail index**.
   - **A review phase** resumes from its ledger mark and its index's `[ ]` entries, never from a file's
     existence: regenerate an index on disk whose `*g` is still `[ ]`, unless an answered review question is
     pending for it (§1.3).
   - **`P1` and `P2`** have no detail index: the planning walker's saved walk gives the position, as
     `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` →
     `## Override 2 — resumability` applies it. Where the walk and this ledger disagree, this ledger wins.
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
  clarification-digest write) and **immediately before** the terminal entry's flip. In the task engine that is
  when `D` is the only Phase D entry still `[ ]`, and the check covers `Dd`, `Ds`, `Do` and `Dc` with every
  other entry.
- **What is read.** The committed ledger, whole — both checklist sections and the `## Run mode` block's
  `phases:` line — and the live `devscene.config.json`.
- **The predicate.** Every phase entry **other than the terminal entry itself** is `[x]` or `[-]`, **and**
  the recorded `phases:` line matches the live `devscene.config.json`.
- **Pass.** Flip the terminal entry and continue to the Done summary.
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
All four converge on the same artifacts (`PAUSE_PROGRESS.md` + `PAUSE_ACK` + end-session) and the same
watcher-owned resume, and differ only in **who notices** and **who resumes**:

| Trigger | Detected by | Path in | Auto-resumes? |
|---|---|---|---|
| Operator pause (`/devscene:branch-pause`) | the operator | drops `<state_dir>/PAUSE` → run honors it at a clean boundary (**§2.2**) | no — waits for `/devscene:branch-resume` |
| **Usage limit** (5 h `five_hour` / weekly `seven_day`) | the **watcher**, parsing `rate_limit_event` off the run's `<branch>.stream.jsonl` — the local daemon for a local run, the job's own watcher (`autonomous-watcher.sh job`) for a remote one | watcher drops `<state_dir>/PAUSE` → run honors it (**§2.2**) | **yes** — watcher records `usage_resume_at` and drops `RESUME` when the window resets; a remote run is resumed by its job, waiting in-job, or else by the `devscene-resume.yml` poller dispatching a new job — never by a `RESUME` dropped locally |
| **API overload** (`529` / `500` / `503`) | the **run itself**, from a failed Agent dispatch | run writes `PAUSE_ACK` directly — **no `PAUSE` request** (**§2.5**) | no — an outage has no predictable reset; waits for `/devscene:branch-resume` (a remote job's bounded exception: §2.5 **Who resumes.**) |
| **Job time budget** (remote execution, GitHub-hosted runner) | the **job's watcher** | drops `<state_dir>/PAUSE` → run honors it (**§2.2**) | **yes** — the next chained job resumes from the ledger |

A remote run's operator pause reaches the job as the `devscene pause <branch>` dispatch the operator's command sends, and the job's watcher drops `PAUSE` into
its checkout, so it is honored by the same §2.2 path. Nothing in §2.2 or §2.4 changes for a remote run.

So the usage gate is *not* a self-pause: it is watcher-detected and routed through the ordinary request/ack
path. §2.5 is the only **run-initiated** pause, which is why it is the only one that writes `PAUSE_ACK` with no
`PAUSE` present (§2.4 explains why that is sound).

⚠️ Note where the load-bearing difference lies. Detection could in principle move to the watcher for the
overload case too (it already tails the same stream) — but that alone would **not** fix a false `completed`:
a watcher-dropped `PAUSE` is only honored at the run's next safety-contract checkpoint, and a run that ends
its turn before reaching one still exits `rc=0` with no `PAUSE_ACK` and is paused `unfinished`. **The ack is
what fixes classification**, so the run-side rule in §2.5 is required regardless of who does the detecting.

### 2.1 Files — FLAT under `<state_dir>/`, machine-local (never commit them)
| File | Role | Written / removed by |
|---|---|---|
| `<state_dir>/PAUSE` | **request** (input): pause this run | user drops it (or `/devscene:branch-pause`); **watcher** removes on resume |
| `<state_dir>/PAUSE_PROGRESS.md` | append-only pause note (phase, ledger state, next step) | driving fork appends; kept across resumes by the local watcher; a remote job keeps it only on a pause resume of a job that paused for the same engine (§2.3) |
| `<state_dir>/PAUSE_ACK` | **ack**: "I actually paused" (drives registry `paused`) | driving fork **writes** (never `touch` — §2.2b); also written *unrequested* on a §2.5 self-pause; **watcher** removes on resume |
| `<state_dir>/RESUME` | **trigger** (input): resume this run | user drops it (or `/devscene:branch-resume`); **watcher** removes on resume |

They are **flat** under `<state_dir>/` — deliberately **never** a `<state_dir>/pause/` subdir, because on a
case-insensitive filesystem (macOS default) `<state_dir>/PAUSE` and `<state_dir>/pause/` are the **same path**
and collide (a `mkdir <state_dir>/pause` fails whenever `<state_dir>/PAUSE` exists).

### 2.2 Honoring a PAUSE (driving fork, folded into the safety contract)
The safety contract runs **before every Agent dispatch** and already does the per-run `<state_dir>/STOP` check.
**Immediately after the STOP check**, add:

1. `ls <state_dir>/PAUSE` — if **absent**, continue normally.
2. If **present**, check for uncommitted **tracked** changes by running the **bare** command
   `git status --porcelain` (no `-C`, no pipe) and **inspecting the output yourself**. Two traps to avoid —
   one about what you read, one about the headless profile: (a) do **NOT** pipe to `grep` — a piped form is
   not refused (`allow-safe-compounds.sh` never splits on `|`, so the pipe is answered by the permission
   profile, which allow-lists both halves: `Bash(git status:*)` and `Bash(grep:*)`), it just hands you a
   filtered view instead of the lines the classification below is stated over; and (b) do **NOT** add `-C <repo_root>`
   — only a **bare** `git status …` matches the `Bash(git status:*)` allow entry, whereas
   `git -C <worktree-root> status` matches **no** allow entry (the generated permission profile at
   `.claude/settings.autonomous.json` allow-lists `Bash(git status:*)` and carries no `git -C …` entry at all, so
   any `-C` form matches no `allow` or `deny` rule) and is refused. The bare form is correct because the
   run's cwd is the run-copy root (the engine never `cd`s) and `git status` reports the whole run copy's tracked
   state regardless. Read its lines: if every line begins with `??` (untracked) or there is no output, the
   **tracked** tree is clean; any line NOT beginning with `??` (a staged/modified/renamed/deleted tracked
   path) means dirty-tracked. Untracked `<state_dir>/…` artifacts are tolerated — the same clean-of-tracked-changes
   invariant the watcher's run-copy reuse check uses (the watcher applies it with a pipe; the engine states it
   over unfiltered output).
   - **Planning artifacts only (the two plan-writing forks)** — the driving fork is a plan-writing fork, and
     every line of that output not beginning with `??` names a path inside the fork's planning path set (the
     fork names its planning path set and its partial artifact kind with the kind's round flags): commit the
     round so far, then honour the pause.
     1. Commit the round so far with
        `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact <the fork's partial kind> <the fork's round flags> --push`,
        the round flags carrying the round of the dispatch the pause interrupts — for a set, the set's round.
        It is the call's only command, spelled as §1.6 spells it, with no shell expansion anywhere in it; the
        kind's artifact-table row is the planning path set it stages, so it names no path. Untracked planning
        artifacts are committed by this same call. Exit 3 (nothing to commit) is normal and still pushes; the
        wrapper re-syncs a landed exit 1 itself and exits 0.
     2. Honour the pause now, as **Clean-tracked** below states.

     A tracked change outside the fork's planning path set makes the tree **Dirty-tracked**, unchanged.
   - **Dirty-tracked** (a unit is mid-commit, between an implementer and its commit call): do **NOT** pause
     yet. Let the loop proceed through the next commit that cleans the tree (a bounded commit call),
     and honor the pause at the following checkpoint — which will be clean. This keeps the pause at a clean
     boundary so resume is identical to a fresh re-launch.
   - **Clean-tracked**: honor the pause now —
     a. Append an entry to `<state_dir>/PAUSE_PROGRESS.md`: a timestamp, the current phase (from the ledger),
        the active detail-index state, and the exact next step. **Append, never overwrite** (a run may pause
        more than once) — use the **`Write` tool** (Read the existing file, if any, then Write back its
        content plus the new entry) or `echo "<entry>" >> <state_dir>/PAUSE_PROGRESS.md`. Both are allowed;
        `Edit(/<worktree_glob>/**)` (which covers the `Write` tool) and `Bash(echo:*)` are on the profile.
        **A permission rule naming an absolute path needs a `//` prefix — for `Read` and `Edit` alike — a
        `Write` path rule is never consulted**: `//` anchors the rule at the filesystem root, whereas a single leading `/` is resolved relative to the settings source root
        and so names a path nobody has. That `//` is one written slash plus the path's own leading one —
        `<worktree_glob>` is already absolute, so the rule carries two slashes and not three; adding a
        third gives the same silent nothing from the other side.
     b. Create the ack marker `<state_dir>/PAUSE_ACK` with the **`Write` tool** (an empty/one-char file) or
        `echo "" > <state_dir>/PAUSE_ACK`. **Do NOT use `touch`** — `Bash(touch:*)` is **not** on the allow list
        and is refused in the headless `-p` profile (same trap as the `-C` form above).
     c. Emit a one-line `PAUSED: <branch> — <phase>` to the run log (ordinary assistant output — no shell).
     d. **End the session** — truly stop and yield. Do NOT spin, poll, sleep, or re-dispatch. Ending the
        session is what makes the pause free of dispatch cost (same rule as a clarification park).

**A round's set.** A plan-writing fork whose next action is a set of gate dispatches runs this check
once, before the set's first dispatch, never between two of them. A PAUSE placed while a set is out waits
for every dispatch of the set to return, and is honoured at the join: the set's returns are all in and
recorded, the round's result is known, the fork's per-round commit has landed, and the check before the
next dispatch pauses, its **Planning artifacts only** commit exiting 3. `<n>` / `<k>` is the set's round.

Do **not** delete `<state_dir>/PAUSE` yourself (the watcher owns its lifecycle, and `rm` is not allow-listed in
the generated profile — only `rm -rf` is on its deny floor, so a bare `rm` is refused). The
`PAUSE_PROGRESS.md` append and `PAUSE_ACK` write are ordinary `<state_dir>/…` writes (allowed under the profile)
and are the run's only actions before ending.

Granularity note: the safety contract only regains control **between** dispatches, so pause is inherently
between-dispatch — an in-flight sub-agent (a long QA test, a review generation) finishes first. Letting a
pending commit call also finish (the dirty-tracked case above) costs at most one bounded call and is worth
it for a clean-boundary resume. A plan-writing fork's pause defers no dispatch beyond the set already out:
a plan round's set returns as a whole before the check runs again (**A round's set.** above), and its
partial commit (**Planning artifacts only** above) is what makes the boundary clean.

### 2.3 Resuming
The **watcher** owns the resume: on a `<state_dir>/RESUME` trigger for a `paused` run (kill-switch off, under
cap) it deletes `PAUSE` + `RESUME` + `PAUSE_ACK`, **keeps** `PAUSE_PROGRESS.md`, flips the registry to
`running`, and re-launches the same engine with a pause-resume clause.

In job mode, a carried `PAUSE_PROGRESS.md` is kept only when the job's `resume` is `pause`, the restored `remote_status.json` says `status: paused` without `pause_note_stale: 1`, and its `engine` equals the job's engine. In every other case — a fresh launch (`resume none`), an answer resume (`resume answer`), a pause resume whose previous job did not pause (a stop, a kill, or a zero exit over an unfinished ledger), or a different engine — it is moved aside, never deleted, to `<state_dir>/autonomous_logs/remote_superseded/<epoch>[-<n>]/PAUSE_PROGRESS.md`.
A pause resume whose previous job did not pause — a stop, a kill, or a zero exit over an unfinished ledger — or paused for a different engine, is re-launched with a clause saying there is no pause note, whether or not a note was carried. In both modes, any relaunch after a zero exit over an unfinished ledger gets the same clause, whether the run was recorded `unfinished` or kept the `user`, `usage` or `budget` pause that session never acknowledged: job mode's automatic resume and in-job usage resume, a later job's pause resume, and a local resume alike. That fork resumes from §1.7 alone.

Otherwise the re-entered fork reads `PAUSE_PROGRESS.md` as a hint and resumes via **§1.7 resume-from-ledger**. For a §2.2 pause no dirty-tree
reconciliation is needed, because the pause was taken at a clean tracked-tree boundary and every completed
phase's artifacts are already committed and pushed. A planning pause's partial commit (§2.2 **Planning
artifacts only**) is what makes that boundary clean, so the resumed walk continues at the interrupted dispatch
with the round's files committed — after a pause at a set's join (§2.2 **A round's set.**), at the step the
join led to: the writer's revision after a `FAIL` round; after a `PASS` round, the loop's next step past
convergence (the task-plan loop's UI-test writer, the fix-plan loop's hand-off). A **§2.5 overload self-pause** is the one exception — it
may land mid-unit — and it needs no reconciliation either, for the different reason given there: the stray
edits belong to a unit whose detail-index box is still `[ ]`, so the normal loop re-runs it and supersedes
them.

### 2.4 Why `PAUSE_ACK` is separate from `PAUSE`
`PAUSE` is the *request*; `PAUSE_ACK` is the fork's positive *"I paused"* ack. A run that reaches genuine
completion never writes `PAUSE_ACK`, so `classify_run_exit` can never misread a completion that happened
while a `PAUSE` was sitting there as `paused`. This mirrors how a clarification park uses the *written
question file* (not the request) as the positive park signal.

The separation cuts the other way too, and §2.5 depends on it: because `PAUSE_ACK` is the **sole** signal
`classify_run_exit` keys `paused` off — it never checks whether a `PAUSE` request preceded it — a fork may
write `PAUSE_ACK` **unrequested** and be classified `paused`. No watcher change is needed to support a
self-initiated pause.

### 2.5 Self-pause on sustained API overload (no `PAUSE` request involved)

Every pause in §2.2 is a *reaction* to an external request. This one the run raises **itself**, and it is the
only sanctioned response to an infrastructure failure that no amount of retrying inside the turn can fix.

**Trigger.** An Agent dispatch comes back having died on an API-infrastructure error rather than on anything
the sub-agent did — the run log shows `Agent terminated early due to an API error: API Error: 529 Overloaded`
(likewise `500`, `503`, or `overloaded_error`). This is **not** a sub-agent failure: it does **not** count as
a reviewer `FAIL`, does **not** advance any `>= 5` iteration cap, and does **not** mean the unit is broken.
The dispatch simply never ran.

**Retry budget — three attempts, ≤60 s of in-turn waiting, then pause.**
1. Attempt 1 fails → re-dispatch **immediately** (same unit, same prompt).
2. Attempt 2 fails → **one** bounded backoff of **at most 60 s**, then re-dispatch.
3. Attempt 3 fails → **self-pause** (below). Do not attempt a fourth.

Each re-dispatch re-runs the full safety contract (STOP + PAUSE checks, `.dispatch_counter` increment) and
counts against `MAX_TOTAL_DISPATCHES` like any other dispatch — an overloaded dispatch still costs a slot.

⚠️ **A backoff is not a resumption mechanism, and neither is a `Monitor`.** Do **not** schedule a `Monitor`,
do **not** sleep for minutes, and above all do **not** end the turn "intending to continue once the backoff
elapses". What a headless `claude -p` session does when the turn ends depends on what the turn left pending,
measured on Claude Code 2.1.309, macOS, headless, sandboxed (`docs/sandbox-verification.md`; the Linux
sandbox was not measured — BG9):
- **nothing pending** — the process exits `rc=0` right after the turn ends (BG1);
- **a background Bash task pending** — the process stays alive, is woken when the task completes, runs one
  more turn and then exits `rc=0` (BG5); an unattended run on Claude Code 2.1.308 matched this case (BG7);
- **a `Monitor` pending** — the same, woken when the Monitor's stream ends (BG6).

In the nothing-pending case (BG1) that exit is `rc=0` with no `PAUSE_ACK`, so
`classify_run_exit` finds the ledger unfinished and records the run `paused` with `pause_reason` `unfinished`:
the flow stops mid-phase and waits for `/devscene:branch-resume`. A pending task or
`Monitor` is still no resumption mechanism: the wake-up in BG5 and BG6 is observed behaviour of one CLI
version, not a contract this flow relies on; a session waiting silently gives the stall watchdog no output, so
a silence longer than `STALL_KILL_SECS` (default 2700 s, `<scripts_dir>/autonomous-watcher.sh` →
`STALL_KILL_SECS`) is exposed to a kill-and-resume, and whether the busy-CPU guard (`STALL_BUSY_CPU_PCT`)
spares a silent session has not been measured (BG8); and the STOP and PAUSE checks do not run while the
session sleeps. Writing `PAUSE_ACK` and ending the session is the **only** durable way to survive an outage.

**Action** — identical artifacts to §2.2, minus the request file (there is no `<state_dir>/PAUSE` to leave alone):
   0. **Planning artifacts only** — a plan-writing fork first commits and pushes the round so far exactly as
      §2.2's bullet of that name states, with `<n>` / `<k>` the round of the dispatch that died. Where some
      dispatches of a set returned and others died, the returned verdicts are recorded first, their round
      files stand and are committed by this step, and the dead gates alone are re-dispatched as one set; a
      resume dispatches the gates still pending — or, in a fork whose own resume restarts the whole round,
      the whole set, each gate replacing its own round file. The three-attempt budget counts consecutive
      failures of that re-dispatch. The commit is local
      `git` work and a push, not an API dispatch, so the overload does not bar it. A tracked change outside
      the fork's planning path set skips the commit, and the self-pause proceeds regardless of tree state, as
      below. Without it a session that self-pauses between a writer's revision and the round's commit leaves
      the revision uncommitted, and the next session would review the committed round beside newer drafts.
   a. Append an entry to `<state_dir>/PAUSE_PROGRESS.md` (Write tool or `echo … >>`, per §2.2a) recording — on top
      of the usual timestamp / phase / detail-index state / next step — **the reason** (`API overload — 3
      consecutive dispatch failures`), **the exact dispatch** that could not be placed (its heartbeat label and
      `#<n>`), and **the tracked-tree state** (see the dirty-tree rule below).
   b. Write `<state_dir>/PAUSE_ACK` (Write tool or `echo "" > <state_dir>/PAUSE_ACK`; **never** `touch` — §2.2b).
   c. Emit `PAUSED: <branch> — <phase> (API overload)` to the run log. The `(API overload)` suffix is what tells
      this pause apart from a usage pause or a hand-dropped `/devscene:branch-pause` in the notification's log tail.
   d. **End the session** — truly stop and yield, exactly as §2.2d.

**Dirty-tracked tree — this pause deliberately diverges from §2.2.** §2.2 *defers* a pause while a unit is
mid-commit, letting the next commit call clean the tree first. Under overload the dispatch that call waits on
fails too, so waiting for a clean boundary never terminates. **Self-pause regardless of tree state**, and record
every non-`??` path from the bare `git status --porcelain` in the pause note. This is sound because both
checklists stay honest under §1.2: a phase entry flips only after its recorded outcome, and where that outcome
has an artifact only after that artifact is committed; a detail-index item flips only on its commit call's
commit — so an uncommitted implementer edit necessarily
belongs to a unit still marked `[ ]`. On resume the fork re-enters that unit from its detail index through the
normal loop and the stray edits are superseded. No bespoke reconciliation, and §1.7 is unchanged; only §2.3's
"no dirty-tree reconciliation is needed" sentence is narrowed, because an overload pause is the one pause that
can land mid-unit.

**A lost sub-agent result is re-earned, never trusted from the note.** When the pause lands before the
commit call closing a unit whose sub-agent had already produced a verdict (a `qa-tester` PASS, a reviewer
verdict), that verdict dies with the pause — its index box was never flipped. Record it in the pause note as
an audit hint, but the index stays `[ ]` and the resumed run **re-earns** it; §1.7 step 5 already makes the
ledger and detail indices authoritative and `PAUSE_PROGRESS.md` a hint. Repeating one QA test is the price of
never marking a test passed on the strength of an uncommitted claim.

**Who resumes.** Nothing auto-resumes an overload pause. An outage has no predictable reset the way the 5 h
usage window does, so — unlike the usage auto-pause, which records `usage_resume_at` and drops `RESUME`
itself — the run sits at registry `paused` at zero dispatch cost until a `<state_dir>/RESUME` lands. The operator
resumes it with `/devscene:branch-resume` once the incident is clear. Because the status is genuinely `paused`, both
`/devscene:branch-resume` and `resume_paused_runs` act on it normally, which is precisely what a falsely-`completed`
run denies them.

A remote job is the one exception. There the job's watcher resumes an overload self-pause from the committed
ledger automatically, after a delay (`REMOTE_AUTO_RESUME_DELAY_SECS`), at most `REMOTE_AUTO_RESUME_MAX` times per
run; past that bound the run stays `paused` and waits for `/devscene:branch-resume` as above. The
outage still has no predictable reset — the bound is what answers that there, capping what a persistent fault
can cost.

---

## 3. Interaction with the clean-tree invariant + hard boundary
- **New commit points.** Ledger creation, each ledger flip, a plan-writing fork's round commit and its
  planning-pause commit (§2.2, §2.5) are new autonomous-fork commit points — add them to the **Autonomous-fork commit points — the clean-tree invariant** set in
  `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md`. They keep the tree
  clean-of-tracked-changes at every checkpoint (an Edit-then-commit flip is atomic from the safety contract's
  between-dispatch view).
- **Not dispatches.** Ledger flips/creation are Bash commits, so they do **not** count against any fork's
  `MAX_TOTAL_DISPATCHES`, whatever value the driving fork's core binds — no numeric change is needed.
- **Protected-branch boundary unchanged.** Ledger commits and pause-resume reach only the run's own
  non-protected run branch (the wrapper + `pre-push` hook refuse targets in `<protected_branches>`); the
  flow still ends at "branch ready for review," never merges, never opens a PR.
- **No `rm` in the headless run.** The watcher deletes the pause files; the fork only writes `<state_dir>/…`.
