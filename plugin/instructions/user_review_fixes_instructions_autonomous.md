# Autonomous user-review fix loop

Autonomous variant. Run `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` Phases **A → QA → G → D** verbatim by reference, with the bindings below and the overrides that follow them.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<per_item_findings_root>`, `<qa_review_findings_dir>`, `<qa_fix_findings_root>`, `<round>`) resolve from the core's `## Setup (once per session)`, except these two. Take them from the round `<n>` in the ledger's first line, `(engine: user_review, round <n>)`; the calling command passes them by the same rule:

- `<fix_plan_path>` — `<state_dir>/user_reviews/<branch>_fix_plan.md` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>.md` above it.
- `<fix_finding_dir>` — `<state_dir>/user_reviews/<branch>_fix_plan/` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>/` above it.

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, written `$REPO_ROOT` in the paths below; the commit and push wrapper invocations spell it as the literal path it resolves to. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts live in. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<protected_branches>` | config value | `protectedBranches`, together with the branch `defaultBranch` names — the branches the hard boundary below protects. |
| `<docs_root>` | config value | `docs.root` — the documentation corpus `## Override H`'s docs phase writes into. Read **only** when `phases.docs` is `true`. |

---

## Mode contract — bindings

One row per binding declared in `user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **Surface the blocker live.** Stated in full in ``### `<escalate>` / `<ask>` — the clarification reroute`` below. |
| `<ask>` | **Surface the questions live.** Stated in full in the same subsection below. |
| `<park_answer_lookup>` | `grep -rlF --include='question_*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/` — it searches the branch's directory and its `answered/` archive in one pass, and a directory that does not exist yields no pair; each `question_<n>.md` it prints is a complete pair only when `answer_<n>.md` sits in the same directory. Which park's file names the index: **The Phase G answer lookup.** in ``### `<escalate>` / `<ask>` — the clarification reroute`` below. |
| `<repo_root>` | The **current run copy** root, never the main checkout, resolved as `## Resolved values` above states. Derive it **once at session start**. |
| `<app_root>` | `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string from `$REPO_ROOT`, exactly as written. |
| `<per_unit_review>` | **`on`** — the per-unit `layer-reviewer` step runs between implementer and the commit step, and its convergence cap applies with it. Its body is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --push` — the prefix of **every** commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. Stated in full in ``### `<commit_call>` — the main checkout's wrapper, with `--push` `` below. |
| `<reentry_command>` | `/devscene:branch-start-user-review-fix-autonomous` |
| `<next_step_note>` | **Optional next round.** If the user has further observations after this fix cycle, they drop them with `/devscene:branch-user-review <branch>: <observations>` again — that command computes the next round itself (`<branch>_review_<n>.md`; never an edit-and-re-drop of an already-processed round), and the watcher starts that round, whose fix-plan half produces the matching `<branch>_fix_plan_<n>.md`. This orchestrator does NOT auto-trigger that next round — the user drops it out-of-band when (and if) they want it. |

### `<escalate>` / `<ask>` — the clarification reroute

Both bindings do the same thing and differ only in what triggers them:

- `<ask>`: the `ui-tests-plan-writer` returns an `outcome` of `questions` in QA.0. Surface each `` `ui-tests-plan-writer.questions` `` item as its own question.
- `<escalate>`: every other point where the core, a section it cites, or `## Override L` below names it, and nothing else.

**First apply the ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`), with one exception: a failed Phase-D completion check (`## Override G` below) always goes to the user. For that check, and when the policy says *ask*, **tear down the Phase QA dev server if it is running**, then stop and surface every blocker or question to the user **live** and verbatim. Name the phase, and for each blocker or question the item or finding it arose on, the latest findings-file path where applicable, and the concrete decision needed. Write no file. Once they reply, go on from the point that stopped.

**On resume**, continue Phase A and the QA run (QA.1+) from the `[ ]` entries of their readiness indices, and run QA.0 again while `RU` is `[ ]`. First read **every** top-level answered pair whose `question_<n>.md` names a Phase `A`/`QA`/`D` origin, and **append each question file and its answer to the next dispatch prompt for the blocked item or phase**, each file between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. Never append a pair whose question file names a Phase `G` origin to an item or QA dispatch: `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** states which of those pairs are used. Never append a pair whose question opens `Raised by: user_review_fixes`, `Raised by: user_review_ui_test_plan`, `Raised by: user_review_run_gates`, `Raised by: user_review_docs_survey`, `Raised by: user_review_branch_statistics`, `Raised by: user_review_improvement_observations`, `Raised by: user_review_clarification_digest` or `Raised by: user_review_run_complete` to any dispatch. A pair whose question opens `Raised by: user_review_fix_planning` or `Raised by: user_review_setup` is the flow host's: on a resume, never read its answer and never append the pair to any dispatch. Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone. Leave every pair where it is.

**The Phase G answer lookup.** It finds only a park the run driver raised; with none, G.0 takes its other arms. Such a park's question file names an origin that opens `Phase G` — `Phase G gates`, `Phase G test-fix-plan-writer` or `Phase G architecture-reviewer gate` — and, for the parks the cited `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** names, the index's repo-relative `<test_fix_plan_path>`, the string the `<park_answer_lookup>` row greps for.

**Neither binding reaches a STOP-file halt.**

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call (rows `UR-A`, `E.3` and `G.4`), the core's `--unit ui_test_pass` and G.3 `--unit review_plan_file` phase commits, and this fork's own `--artifact` commits (Override D, Override G, Override L, Override M).

- **Never call the run copy's own copy of the wrapper.**
- **Every placeholder in the call is spelled literally** — `<MAIN_REPO>`, `<repo_root>` and each argument written as the text it resolves to, with no `$` anywhere in the command — and the call is issued once, alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **The push is best-effort inside the wrapper.** `--push` pushes the run branch after exit 0 or exit 3, never after a refusal; no `pushed:` value undoes the commit, and none is escalated: `refused` is the push guard's refusal and needs no action (§1.6).

---

## Override A — worktree-relative reads

Leave every `<state_dir>/…` reference exactly as the core writes it: it already resolves inside this run copy.

---

## Override B — global kill switch

Besides the per-run `<state_dir>/STOP`, honor a **global** kill switch. At session start, if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it. Never look for it under `$REPO_ROOT`, which in a run is the run copy.

---

## Hard boundary — no auto-merge / push / PR (load-bearing, restated intentionally)

The autonomous flow ends at **Phase D "branch ready for review"** and must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

---

## Per-run statistics / Done summary

On Override M's fallback arm, also roll up every assumption made under the ask-vs-assume policy during this run. Where `R3` was already resolved when this session entered, take the fixes' assumptions from the lines opening `**Assumption:** ` in the files under `<fix_finding_dir>`, and from the lines opening `**Assumption:** ` in the files under `<test_fix_findings_dir>` of every gate round of this round's `<gate_key>`.

### Override D — commit the post-user-review statistics file in Phase D (autonomous fork only)

**Trigger / ordering.** Commit once, **after** the D.1 `statistics-plan-writer` dispatch returns and **before** the D.2 Done summary. Where `R5s` is already resolved, skip D.1, this commit and the flip.

**`not_written` gate (skip on failed write).** If D.1 took its `not_written` route (the core's `### D.1`), **skip this commit entirely**, log the cause and flip `R5s` alone, in Override G's flip-alone form.

**Exact staging + commit.** Issue the call once, alone, spelled as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 spells it — `<MAIN_REPO>` and `<repo_root>` each written as the text they resolve to, with no `$` anywhere in the command:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact statistics-update --flip R5s --push
```

**Wrapper exit status (surface the error).** Surface every refusal rather than retrying or bypassing it: **exit 0** (committed, or a landed exit 1 the wrapper already re-synced), **exit 1** (a refusal or a git failure), **exit 2** (protected-branch refusal), **exit 3** (`error: nothing to commit`: the file and the `R5s` tick are already committed, and the call's push still runs), **exit 4** (the branch moved, or its ref could not be locked: nothing committed). On a refused call, which commits neither the file nor the tick, log the `error:` line and flip `R5s` alone.

**The D.2 statistics bullet.** On Override M's fallback arm, a session that did not run D.1 fills the core's **Branch statistics** bullet by this rule, its second arm. With `R5s` resolved, run `git log --format=%s` and read it newest first, down to the first `chore: Add flow-progress ledger for <branch>`, the round's own ledger write:

- A `chore: Update branch statistics for <branch>` line → the path `<state_dir>/branch_statistics/<branch>/statistics.md`, and the `success_rate` headline read from that file's `## Summary`.
- No such line → say that no branch statistics were written for this round. Give the cause from the run driver's `silent-failure` entry about the branch statistics in `<state_dir>/improvement_observations/<branch>.md` where there is one; otherwise say that the cause is unreachable to this session.

---

### Override E — every commit pushes through `--push` (autonomous user-review-fix fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own. The docs phase's document commits (Override H) are the one exception and keep their own push call.

---

## Override G — pause/resume + flow-progress ledger (fixing half)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below. The ledger already exists on entry: never create it.

**Flip the `## Fixing` entries** — each flip an edit of the ledger, then **one** call, issued once, alone, in the form `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 gives it. Every entry is flipped alone except `R5s`, `R5o`, `R5c` and `R5`, which ride on their step's own commit and are flipped alone only where their overrides say so. The flip-alone call:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push
```

`<entry-id>` is the flipped entry's id (`R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o`, `R5c`, `R5`), and every placeholder is written as the text it resolves to. Flip:
- `R3` — after Phase A leaves the fix-plan index's readiness list all `[x]`; on a **zero-finding round**, whose readiness list is empty, at once, and go on to Phase QA.
- `RU` — alone, after QA.0 ends in an `outcome` of `returned`, once `## Override L`'s commit exited 0 or 3, or in `no_ui`. On `questions` or `blocker` leave it `[ ]`, and run QA.0 again with the answer.
- `R4` — after the QA run (QA.1+) passes: the UI-test index all `[x]`, or only per-test-blocked tests left `[ ]` (E.2's round PASS); or on `no_ui`.

  Never flip an `RU` or an `R4` seeded `[-]`, in either direction.
- `RG` — once the cited Phase G's wrapper prints `pass`. A Phase G escalation leaves it `[ ]`, and a resume re-enters Phase G at its `### G.0`.
- **Phase D's five closing entries, in this order.**
  - `R5d` — alone, when **Override H**'s docs phase ends, whichever way it ended, the end where nothing needed a survey included. Never flip an `R5d` seeded `[-]`.
  - `R5s` — as **Override D** states.
  - `R5o` — as **Override I** states.
  - `R5c` — as **Override J** states.
  - `R5` — last. First canonical-doc `### 1.8`'s completion check, over this round's `R1`–`R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o` and `R5c`; where it fails, leave `R5` `[ ]`, emit no Done summary, and halt through the core's `## Stop conditions` entry for it. Then **Override M**, which flips `R5`.

**The phase's dispatch-additions record precedes its flip.** Write and commit the record for a phase — the core's `## Phase boundaries` step — **before** flipping that phase's entry above (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`). For Phase QA, that is before the `R4` flip, or before the `RU` flip where `R4` is `[-]`, because the phase then ends at QA.0. For Phase D, commit it after the statistics step and before `Override I`, and so before the `R5` flip.

**Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7. When the ledger's first `[ ]` entry is before `R3`, run nothing and return to the calling command. Otherwise go to the first `[ ]` `## Fixing` entry, and skip every `[x]` and every `[-]` phase. Within Phase A and the QA run, resume from the phase's own index, the fix-plan index or the UI-test index; at `RU`, run QA.0 from its start; within Phase D, start at its first open closing entry and run no resolved step again.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference, checks `<state_dir>/STOP` before every dispatch; **immediately after** that check apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next clean tracked-tree boundary (append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, end the session).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary. A verdict lost with the dispatch — a `qa-tester` PASS whose mark-pass commit never landed — is re-earned on resume, not trusted from the note: its index box is still `[ ]`. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override H — docs phase (keep the "second brain" in sync) (autonomous fork only)

**Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.**

At the **start of Phase D**, before the D.1 `statistics-plan-writer` dispatch, read `${CLAUDE_PLUGIN_ROOT}/instructions/docs_phase_instructions.md` and follow it. It updates the affected docs under `<docs_root>`.

- **Best-effort — never a gate.** Log any failure and proceed to D.1/D.2.
- **Ledger / resume (Override G).** The docs phase owns `R5d`. A pause before the flip re-enters it; after the flip it never runs again, a failed run of it included.

---

## Override I — improvement observations intake (autonomous fork only)

**Skip this override whole when the ledger's `R5o` is already resolved**, except its **D.2 Done summary.** rule: go on to Override J. With `R5o` open, everything below applies, at **Phase D**, after the statistics step and **before** Override J and Override G's `R5` completion check.

**First, the planning's entries.** The flow host drove the round up to its committed fix plan, **the hand-off** below, and holds what it noticed there. Issue this call once, as one plain foreground command, from `<repo_root>`, every placeholder spelled as the text it resolves to:

```zsh
bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh observations --branch <branch>
```

- `observations: <n> added to <path>` — the call added `<n>` entries to the intake file and committed nothing. The file counts as changed: the module's commit call lands these entries with this session's own.
- `observations: none` — it added none.
- A non-zero exit — log its `flow-walker: ` line and go on with the step.

**Then the session's own.** Record the harness / workflow / architecture problems this session met from the hand-off on: read `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, and follow it with these values:

- **Best-effort — never a gate.** Log any failure and go on.
- **Nothing from before the hand-off.** Add no entry for it, a `note:` line of the planning calls included. The fix plan's round count, **(a)** below, is the one exception: the flow host makes no entry for it.
- **One write per round** by this session, at this single point.
- **Skip the rest of the step when this session observed nothing and the intake file is not on disk**, flipping `R5o` alone. With the file on disk, tracked or not, still enter it.
- **Each dispositioned item is one observation**, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states. Never re-derive an earlier task run's dispositions as this round's. This fork supplies its two inputs:
  - **the detail-file roots** — `<fix_finding_dir>finding_<K>.md`, and the per-test files under `<ui_test_files_dir>`;
  - **the readiness index and item token** — `<fix_plan_path>` with `Finding K`; `<ui_test_index>` with `Test K`.

  Hand D.2 the count `N` and, per item, its token and one-line cause.

**This fork's units and review artifacts (for the trip-wire diff).** A **unit** is the fix plan, a fix-plan finding (Phase A) or a UI test (Phase QA). The roots are named by placeholder, or by the steps that own them; resolve each there, and never spell one out as a `<state_dir>/…` path.

- **(a) Fix-plan convergence gates** — the two gate findings folders that `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Dispatch blocks` names in the `findings_folder:` lines of the business-parity gate's block (gated on `phases.parity`) and the architecture gate's block. This cycle's rounds are the `review_<k>.md` files under its own `user_review_<N>/` in both. The fix plan's round count is the number of distinct `<k>` across the two, never a file count (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`). A failed round is one whose files carry a `verdict: FAIL` line.
- **Fix-plan rounds (Phase A)** — the index at `<fix_plan_path>`, each finding's detail under `<fix_finding_dir>` (`finding_<K>.md`).
- **Per-unit layer-reviewer rounds (Phase A)** — `<per_item_findings_root>` (`item_<K>/review_<i>.md`).
- **QA rounds (Phase QA)** — `<qa_review_findings_dir>`, with the per-item reviewer findings under `<qa_fix_findings_root>` (`item_<N>/`). Count round folders as the module's **round-suffixed folder** text states, and only those this cycle created: from the `<round>` QA.1+ resolved onward, and none where the QA run was skipped.
- **Test-fix rounds (Phase G)** — the index at `<test_fix_plan_path>`, one per `<gate_round>`, with its findings under `<test_fix_findings_dir>` and the per-item reviewer findings under `<test_fix_findings_root>` (`item_<N>/`). Count only this cycle's `<gate_key>`.
- **Rework after resume** — the ledger and pause log `## Override G` names, counting only work redone from the hand-off on.

This fork binds `<per_unit_review>` **`on`**, so **Reviewer overlap** and **Zero-yield phase** measure its per-unit `layer-reviewer` too.

**Cap pressure.** `MAX_TOTAL_DISPATCHES` is the constant in `user_review_fixes_instructions_core.md` → `## Setup (once per session)`.

**Ledger / resume (Override G).** The step owns `R5o`. The module's `--artifact observations` call also carries `--flip R5o`. Flip `R5o` alone when the step changed no file or its commit did not land, after any revert the module's `## Commit mechanics` asks for. A resumed round appends only what its own session observed, and never rewrites or drops an earlier block.

**D.2 Done summary.** Only on Override M's fallback arm, emit the module's bullet (`📋 <N> improvement observation(s) logged → …`, omitted when none were logged) beside the branch-statistics bullet, `<N>` being the entries the `observations` call added plus this session's own. A session that skipped this override takes `<N>` from what the run driver logged in this round:

1. Run `git log --format='%h %s'` and read it newest first, down to the first `chore: Add flow-progress ledger for <branch>`, the round's own ledger write; that line's hash is `<ledger_hash>`.
2. Count the lines opening `## ` in `git show HEAD:<state_dir>/improvement_observations/<branch>.md`, and in `git show <ledger_hash>:<state_dir>/improvement_observations/<branch>.md`. A commit that does not hold the file counts 0.
3. `<N>` is the first count less the second. Leave the bullet out when `<N>` is 0 or less.

**Narrow findings-read exception.** The module's `## Reading review findings — the narrow Phase-D exception` applies to the core's path-only findings rule (`## What you must NOT do`, and D.2's scan of `<per_item_findings_root>`), at this single Phase-D point only.

---

## Override J — clarification digest (autonomous fork only)

**Skip this override whole when the ledger's `R5c` is already resolved**, except its **D.2 Done summary.** rule: go on to Override G's `R5` completion check. With `R5c` open, everything below applies.

At **Phase D**, after Override I and **before** Override G's `R5` completion check, write the branch's clarification digest: read `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` and follow it.

- **Best-effort — never a gate.** Log any failure and go on.
- **Per branch, not per round.** Append only the blocks whose `## question_<n>` key the file does not already carry, whichever run or round wrote them.
- **Ledger / resume (Override G).** The step owns `R5c`. The module's commit call also carries `--flip R5c`. Flip `R5c` alone when the step changed no file, a branch that parked on nothing included, or its commit did not land, after any revert the module's `## Commit mechanics` asks for.
- **D.2 Done summary.** Only on Override M's fallback arm, emit the module's bullet (`📋 <N> clarification(s) digested → …`, omitted when this session wrote none) beside the improvement-observations bullet. A session that skipped this override takes `<N>` from what the run driver digested in this round:

  1. Take `<ledger_hash>` as Override I's **D.2 Done summary.** step 1 does.
  2. Read `git show HEAD:<state_dir>/clarification_digests/<branch>.md` and `git show <ledger_hash>:<state_dir>/clarification_digests/<branch>.md`. In each, count the lines that are exactly `## question_<n>` with nothing after the number, leaving out quoted text as `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` → `## The entry format` → **The heading is the key.** defines it. A commit that does not hold the file counts 0.
  3. `<N>` is the first count less the second. Leave the bullet out when `<N>` is 0.

---

## Override K — headless QA skip (autonomous fork only)

On Override M's fallback arm, when the active round's ledger carries `remote-skipped: qa` on its recorded `## Run mode` block (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3`), the core's `### D.2 Done summary` QA (Phase QA) bullet is replaced by this line, and none of that bullet's arms is used:

`` QA (Phase QA): skipped — this round was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the round's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging. ``

Where `<ui_test_index>` does not exist, use this line instead:

`` QA (Phase QA): skipped — nothing to run: the branch renders no UI, so it has no UI-test plan. ``

A block with no `remote-skipped:` line, or `remote-skipped: none`, leaves the core's bullet in force.

---

## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)

**Trigger.** Commit right after the writer of the core's `### QA.0 Update the UI-test plan` returns carrying `` `ui-tests-plan-writer.ui_test_index` ``, on an `outcome` of `returned` **or** of `questions`, and before acting on anything else in that return. Do not commit on an `outcome` of `no_ui`.

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ui-test-plan --push
```

Issue it once, alone, spelled as `### Override D` → **Exact staging + commit.** spells its call. A writer whose `` `ui-tests-plan-writer.ui_test_index` `` or `` `ui-tests-plan-writer.ui_test_files_dir` `` names a path other than this flow's `<ui_test_index>` and `<ui_test_files_dir>` is a `<escalate>`. **Wrapper exit 3** (nothing to commit) is normal, on a resume too. Surface any other non-zero exit, as in `### Override D` → **Wrapper exit status (surface the error).**

**The D.2 UI-test plan bullet.** On Override M's fallback arm, every session of this fork, the one that ran QA.0 included, fills the core's **UI-test plan (QA.0)** bullet by this rule, in place of the core's `git status` rule. With `phases.qa` `false` on the recorded `phases:` line, use the core's "phase not enabled" arm. Otherwise run `git log --format=%s` and read it newest first, down to the first `chore: Flow progress <entry-id> for <branch>` whose `<entry-id>` is `R1`, `R2` or `R3`:

- A `chore: Add UI-test plan for <branch>` line → **updated**, even when this session's own QA.0 run changed no file.
- No such line, and `<ui_test_index>` on disk → **nothing to add**.
- No `<ui_test_index>` on disk → the `no_ui` arm.

Take `` `ui-tests-plan-writer.tests_count` `` from the writer's return where this session has one; otherwise say the count is not available.

---

## Override M — the round's section of the run summary (autonomous fork only)

This override replaces the core's `### D.2 Done summary` bullet list. Run it once Override G's `R5` completion check has passed and before `R5` is flipped. Spell every command as the `<commit_call>` subsection states. It is best-effort, never a gate: no exit of any call below is a `<escalate>`.

1. Run `bash <scripts_dir>/run-summary.sh write-round <branch>` as one plain foreground command.
2. On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --flip R5 --push` once, alone. Exit 0 or 3: `R5` is ticked; go to the closing message. Exit 4: issue the same call once more.
3. On any other exit of step 2's call, or a second exit 4: log the `error:` line, run `bash <scripts_dir>/run-summary.sh put-back <branch>` as one plain foreground command, log its `run-summary: <cause>` line if it fails, then flip `R5` alone, in Override G's flip-alone form, and go to the closing message.
4. When step 1 exits non-zero: flip `R5` alone, in the same form, and take the fallback arm.

**The closing message** is the section step 1 printed after its `written:` / `unchanged:` line, verbatim, followed only by what this session alone knows:

- the gate runs this session saw go uncollected, worded as the core's `### D.2 Done summary` → **Run gates** bullet words them;
- where the QA run ran in this session, the confirmation that its dev server has been torn down, and `liveness unverified` with its reason where the core's **QA (Phase QA)** bullet calls for it;
- where this session holds it, the cause of a blocked test, or of a statistics, observations or digest step that wrote or committed nothing;
- an assumption this session made that the section does not list;
- the commit outcome, when step 2 did not land.

Then close with `<next_step_note>`, and stop.

**The fallback arm** is the core's `### D.2 Done summary` bullets, with this fork's own rules for them, after one line naming the failure and quoting step 1's `run-summary: <cause>` stderr line.

---

## What this file does NOT redefine

Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. Seven changes apply: `## Resolved values` takes `<fix_plan_path>` and `<fix_finding_dir>` from the ledger's round, Override G's PAUSE check follows the STOP check, Override M replaces D.2's bullet list, Override K replaces D.2's QA bullet when the ledger records `remote-skipped: qa`, Override L commits after QA.0 and replaces the core's `git status` rule for D.2's UI-test plan bullet, Override D states D.2's Branch statistics rule for a session that did not run D.1, and Override I may read findings files at Phase D.
