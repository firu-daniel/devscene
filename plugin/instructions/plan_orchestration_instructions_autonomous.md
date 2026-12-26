# Autonomous orchestrator loop

Autonomous variant. Run `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` Phase **E** verbatim by reference, with the bindings below and the overrides that follow them.

**Phase E is the whole of this fork.** Where the core sends Phase E on to Phase G, flip `E` as `## Override G` states and return to the calling command, whose steps start the flow host again. Run no other phase of the core: every step after the flip of `E` is the flow host's.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<ui_test_index>`, `<qa_review_findings_dir>`, …) resolve from the core's `## Setup`. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts this file invokes by path live in. |
| `<protected_branches>` | config value | `protectedBranches`, together with the branch `defaultBranch` names — the branches the hard boundary below protects. |

---

## Mode contract — bindings

One row per binding declared in `plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **Surface the blocker live.** Stated in full in the **`<escalate>` — the clarification reroute** subsection below. |
| `<ask>` | **Surface the question live and verbatim**, without consulting the ask-vs-assume policy. Write no file, and go on once the user replies. |
| `<park_answer_lookup>` | `none` |
| `<repo_root>` | The **current run copy** root, never the main checkout — resolved exactly as `## Resolved values` above states, and written `$REPO_ROOT` in the paths below; the commit and push wrapper invocations spell it as the literal path it resolves to. Derive it **once at session start**. |
| `<app_root>` | `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string from `$REPO_ROOT`, exactly as written. |
| `<per_unit_review>` | **`off`** — the per-unit `layer-reviewer` step does **not** run between implementer and the commit step, and its `iteration >= 5` convergence cap does not apply. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --push` — the prefix of **every** commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. Stated in full in the **`<commit_call>` — the main checkout's wrapper, with `--push`** subsection below. |
| `<reentry_command>` | `/devscene:branch-start-plan-autonomous` |
| `<planning_command>` | `/devscene:branch-start-plan-autonomous` |
| `<next_step_note>` | `none` |

### `<escalate>` — the clarification reroute

When an agent is genuinely blocked, first apply the **ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). Two cases escalate without consulting it: a workflow park point (**A workflow park point.** below), and a `layer-implementer` blocker, which that agent returns only after applying the policy itself (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**). In those cases, and when the policy says *ask*, tear down the Phase E dev server if it is running, then stop and surface every question or blocker to the user **live** and verbatim, with whatever the core's site names. Write no question file. Once they reply, go on from the point that stopped.

**A pair a parked run left.** No step of this fork reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names. Never pass one to an agent, and leave every pair where it is.

**A workflow park point.** A `` `layer-implementer.blocker` `` that opens `workflow park point: ` (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**) always stops the flow. Surface live, and write no question file:

- the detail file the blocker names, and that file's `### Workflow change (applied by hand)` section, copied verbatim, heading line included;
- the hand route: in the checkout this session runs in, commit the change on `<branch>`, on top of its current tip, and push it by hand. A commit made in another checkout counts only once this checkout's `<branch>` holds it. Put any command you name in its own fenced block, one command per line;
- that the user answers only after the push, and that an answer alone changes nothing.

Once they reply, dispatch the unit again: `layer-implementer` checks the branch tip and returns the same blocker if the change is not there.

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call, the core's `--unit review_plan_file` and `--unit ui_test_pass` phase commits, and this fork's own `--artifact` commits (Override G).

- **Never call the run copy's own copy of the wrapper.**
- **Every placeholder in the call is spelled literally** — `<MAIN_REPO>`, `<repo_root>` and each argument written as the text it resolves to, with no `$` anywhere in the command — and the call is issued once, alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **The push is best-effort inside the wrapper.** `--push` pushes the run branch after exit 0 or exit 3, never after a refusal; no `pushed:` value undoes the commit, and none is escalated: `refused` is the push guard's refusal and needs no action (§1.6).

---

## Override A — worktree-relative reads

- **The QA-user reservation is the qa-tester's.** The qa-tester reserves and releases its own user: never reserve one or read credentials yourself, and leave the reserve script's invocation exactly as the qa-tester writes it.
- Leave every `<state_dir>/…` reference exactly as the core writes it: it already resolves inside this run copy.

---

## Override B — global kill switch

Besides the per-run `<state_dir>/STOP`, honor a **global** kill switch. At session start, if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it. Never look for it under `$REPO_ROOT`, which in a run is the run copy.

---

## Hard boundary — no auto-merge / push / PR (load-bearing, restated intentionally)

This fork must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

---

## Override E — every commit pushes through `--push` (autonomous task fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own.

---

## Override F — per-unit review off

`<per_unit_review>` is bound **`off`** above, so `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step` is off for the one unit-loop substitution row this session runs: **`E.3`**.

---

## Override G — pause/resume + flow-progress ledger (autonomous fork only)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below.

**Flow-progress ledger — the flip of `E`.** The ledger `<state_dir>/flow_progress/<branch>_progress.md` exists on entry: never create it. Flip `E` and no other entry: every other one is the flow host's. **Leave a `[-]` exactly as you find it: never flip one to `[x]`, and never flip one back to `[ ]`.**

Flip `E` once Phase E is resolved, which is any of: QA passed (UI-test index all `[x]`), QA passed with only per-test-blocked tests left `[ ]` (E.2's round PASS), the **E.1 all-`[x]` short-circuit**, or the phase **skipped for want of a UI-test plan** (`no_ui` / `<ui_test_index>` absent). In this order:

1. Add the entries `## Override I` asks for before the flip.
2. Write and commit the phase's dispatch-additions record, where it owes one — the core's `## Phase boundaries` step (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`).
3. Edit the ledger, then issue this call once, alone, as canonical-doc §1.6 states, with every placeholder written as the text it resolves to:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry E --push
```

**Cap exhaustion.** If Phase E exhausts one of its caps without converging, the flow **halts** with `E` still `[ ]`: do **not** flip it, and do **not** return to the calling command's steps.

**Resume-from-ledger.** On **every** (re-)entry, before doing any work of Phase E, read the ledger as canonical-doc §1.7 states. When its first `[ ]` entry is `E`, look at the merged index of the latest QA round, read as `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review` states: where it is committed with a `[ ]` entry, start the dev server (E.0) and resume at E.3 for that round; otherwise run Phase E from its start, which tests only the entries still `[ ]` in the UI-test index. When it is any other entry, or none is `[ ]`, run nothing and return to the calling command.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference before every dispatch, already checks `<state_dir>/STOP`; **immediately after** that check, apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next **clean tracked-tree boundary** (untracked `<state_dir>/…` tolerated): append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, and **end the session**. Do not delete `<state_dir>/PAUSE`.

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary — under overload the cleaning commit call would fail too. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override I — improvement observations intake (autonomous fork only)

Write what went wrong in the interactive tests to the notes file, `$REPO_ROOT/<state_dir>/scratch/session_observations/<branch>.md`. The flow host takes it over from there. Of `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, follow `## What the orchestrator may log — rules`, `## The entry format` and the parts named below, and nothing else.

**How to add an entry.** Read the notes file first. When it already holds an entry with the same `## ` heading, add nothing. Otherwise append the entry with the file tool and leave the earlier ones as they are. Entries an earlier session of this phase left count towards the module's cap of 5.

**Note a problem when you meet it**, before you go on, halt or pause. Two facts the core's Phase E keeps for its `### D.2 Done summary` are such problems, because this fork writes no summary: a blocked test with its cause, and a dev server whose liveness was not verified.

**Before you flip `E`**, unless the phase was skipped, add these from the committed files. They do not count towards the cap of 5:

- **Three or more QA rounds** — one entry headed `## The interactive tests needed three or more QA rounds`, `category: optimization`. A round counts when `HEAD` holds a merged index, `qa_review_0.md`, in that round's `<qa_review_findings_dir>`. Report the count and the split the module's **Comparing rounds** rules give. Where the entry is already there with another count, correct it in place.
- **A finding closed without a fix** — one entry per commit, headed `## QA finding <K> was closed without a fix (<short SHA>)`, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states. The readiness indices are the merged indices of every round, with `Finding K`, and the detail-file roots are their folders. Keep only a commit that changes one of those indices: another review's commit can carry the same token.

These bind every entry:

- Write no other observation: no other trip-wire of the module, and nothing about another phase.
- Run no machine-path check, never commit the notes file, and flip no entry for it.
- **Best-effort — never a gate.** Log any failure and go on.
- A halt or a pause leaves the notes file as it is, for the next session.

**Narrow findings-read exception.** The module's `## Reading review findings — the narrow Phase-D exception` applies to the core's path-only findings rule (`## What you must NOT do`) at one point only, before the flip of `E`, and only to the finding titles of the merged indices.

---

## Autonomous-fork commit points — the clean-tree invariant (single source of truth)

> **The run copy's working tree is clean at every engine checkpoint** — launch, planning convergence, and "branch ready for review." Each autonomous-fork commit point exists to keep that precondition honest.

`gate` marks a point where a refusal stops the run. On any other point, the cited heading states what a refusal does.

**Task flow**, in run order:

- On a branch the watcher prepared, the watcher's own commit of the copied prompt — `<scripts_dir>/autonomous-watcher.sh` → `THE COMMIT DECISION`.
- Planning, implementation and the reviews, from a re-screened input edit to the flip of `C2f`, the ledger's creation, every flip up to that one, and the commits of every task, review, review fix and reviewer's report included: one point, made by the flow host before this fork starts. Commit none of it here.
- Phase E's dispatch-additions record, before the flip of `E` — `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- The flip of `E`, this session's last commit — `## Override G`.
- Everything after it, from the gates to the end-of-run fixes, the documentation phase, the closing steps and every later flip included: one point, made by the flow host. Commit none of it here.

**User-review-fix flow**, in run order; the ledger's writes and the dispatch-additions record recur through the round:

- A re-screened input edit, at launch before any other commit — `${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## The steps` step 4. `gate`
- The flow-progress ledger: its creation, its re-seed and every flip — `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.6`.
- The dispatch-additions record, at the end of each phase that owes one and before that phase's flip, or once at a planning loop's convergence — `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- The lessons ledger, after each initial write of the fix plan — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 5 — commit the lessons ledger after the writer's initial write`.
- Each fix-plan review round — the same file → `## Override 6 — commit each fix-plan review round`. `gate`
- The round so far, before a fix-planning pause is honoured — the same file → `## Safety scaffolding (delta — the core states none)`. `gate`: a planning pause never honours a dirty tree.
- The fix plan and the source review, at convergence — the same file → `## Override 3 — commit the fix plan + source review after the gates converge`.
- The QA.0 UI-test plan augment, before E.0 — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)`.
- The docs target list and the documents, in Phase D before the post-user-review statistics — `${CLAUDE_PLUGIN_ROOT}/instructions/docs_phase_instructions.md` → `## Loop`.
- The post-user-review statistics, in Phase D — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md` → `### Override D — commit the post-user-review statistics file in Phase D (autonomous fork only)`.
- The round's improvement observations, in Phase D — the same file → `## Override I — improvement observations intake (autonomous fork only)`.
- The round's clarification digest, in Phase D — the same file → `## Override J — clarification digest (autonomous fork only)`.
- The round's section of the run summary, `<state_dir>/run_summaries/<branch>.md`, with the `R5` flip, the round's last commit — the same file → `## Override M — the round's section of the run summary (autonomous fork only)`.

Every point the session commits pushes in the same call as its commit. The exception is the free-form commits of the user-review-fix flow's docs phase and of the docs flow, which push with `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>` right after. No failed push undoes a commit or is escalated.

---

## What this file does NOT redefine

Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`. Three changes apply: Phase E ends at the flip of `E` and the return to the calling command, Override G's PAUSE check follows the STOP check, and Override I writes the notes file and may read the merged QA indices' finding titles before that flip.
