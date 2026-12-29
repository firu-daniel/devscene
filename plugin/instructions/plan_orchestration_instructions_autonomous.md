# Autonomous orchestrator loop

Autonomous variant. Run `### E.3 Fix loop` of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` verbatim by reference, with the bindings below and the overrides that follow them.

**The fixes of one failed round of interactive tests are the whole of this fork.** The core's `## Setup`, `## Safety contract — applies before EVERY Agent dispatch` and `## What you must NOT do` bind them. Skip the reset in step 5 of that `## Setup`: go on from the count `<state_dir>/.dispatch_counter` holds. Run no other step of the core's phases: the tests, their dev server and every other step of the run are the flow host's.

**The list to fix** is the file the flow host's `findings:` line names. Take these three paths from that line, anew each time the calling command sends you here, instead of from the core's `## Setup`:

- `<qa_review_path>` — that path with its leading `<repo_root>/` removed: the commit call refuses an absolute one.
- `<qa_review_findings_dir>` — the folder `<qa_review_path>` sits in, with a closing `/`.
- `<qa_fix_findings_root>` — `<state_dir>/qa_review_point_reviews/` followed by the name of that folder and a `/`, so it carries the same round suffix.

**When every entry of the list is `[x]`**, on entry included, do not go on to the core's E.4. In this order:

1. Add the entries `## Override I` asks for after the last fix.
2. Write and commit the dispatch-additions record of these fixes, where they owe one — the core's `## Phase boundaries` step (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Commit mechanics`).
3. Return to the calling command, whose steps start the flow host again.

Where a halt or a pause ends the fixes with an entry still `[ ]`, end there and do not return to the calling command.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<story_path>`, …) resolve from the core's `## Setup`, except the three the opening above takes from the `findings:` line. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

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

When an agent is genuinely blocked, first apply the **ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). Two cases escalate without consulting it: a workflow park point (**A workflow park point.** below), and a `layer-implementer` blocker, which that agent returns only after applying the policy itself (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**). In those cases, and when the policy says *ask*, stop and surface every question or blocker to the user **live** and verbatim, with whatever the core's site names. Write no question file. Once they reply, go on from the point that stopped.

**A pair a parked run left.** No step of this fork reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names. Never pass one to an agent, and leave every pair where it is.

**A workflow park point.** A `` `layer-implementer.blocker` `` that opens `workflow park point: ` (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**) always stops the flow. Surface live, and write no question file:

- the detail file the blocker names, and that file's `### Workflow change (applied by hand)` section, copied verbatim, heading line included;
- the hand route: in the checkout this session runs in, commit the change on `<branch>`, on top of its current tip, and push it by hand. A commit made in another checkout counts only once this checkout's `<branch>` holds it. Put any command you name in its own fenced block, one command per line;
- that the user answers only after the push, and that an answer alone changes nothing.

Once they reply, dispatch the unit again: `layer-implementer` checks the branch tip and returns the same blocker if the change is not there.

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call, and the `--artifact dispatch-additions` commit of the fixes' record.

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

**Flow-progress ledger.** Every entry of `<state_dir>/flow_progress/<branch>_progress.md` is the flow host's, `E` included: never create, edit or commit that file.

**Resume.** Start only from a `next: E` with a `findings:` line that the flow host printed in this session. The first `[ ]` entry of the list that line names, read as `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review` states, is the next fix. Never pick the list from the ledger or from a folder.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference before every dispatch, already checks `<state_dir>/STOP`; **immediately after** that check, apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next **clean tracked-tree boundary** (untracked `<state_dir>/…` tolerated): append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, and **end the session**. Do not delete `<state_dir>/PAUSE`.

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary — under overload the cleaning commit call would fail too. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override I — improvement observations intake (autonomous fork only)

Write what went wrong in the fixes to the notes file, `$REPO_ROOT/<state_dir>/scratch/session_observations/<branch>.md`. The flow host takes it over from there. Of `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, follow `## What the orchestrator may log — rules`, `## The entry format` and the parts named below, and nothing else.

**How to add an entry.** Read the notes file first. When it already holds an entry with the same `## ` heading, add nothing. Otherwise append the entry with the file tool and leave the earlier ones as they are. Entries the fixes of an earlier round or an earlier session left count towards the module's cap of 5.

**Note a problem when you meet it**, before you go on, halt or pause.

**After the round's last fix**, before you return, add one entry for each finding closed without a fix, from the committed files. These do not count towards the cap of 5. Write one entry per commit, headed `## QA finding <K> was closed without a fix (<short SHA>)`, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states. The readiness indices are the merged indices of every round, `qa_review_0.md` in `<state_dir>/qa_reviews/<branch>_qa_review/` and its round-suffixed siblings, with `Finding K`, and the detail-file roots are their folders. Keep only a commit that changes one of those indices: another review's commit can carry the same token.

These bind every entry:

- Write no other observation: no trip-wire of the module, and nothing about the tests themselves, their server or their rounds, or about another phase.
- Run no machine-path check, and never commit the notes file.
- **Best-effort — never a gate.** Log any failure and go on.
- A halt or a pause leaves the notes file as it is, for the next session.

---

## Autonomous-fork commit points — the clean-tree invariant (single source of truth)

> **The run copy's working tree is clean at every engine checkpoint** — launch, planning convergence, and "branch ready for review." Each autonomous-fork commit point exists to keep that precondition honest.

The heading a point cites states what a refusal does.

**Task flow**, in run order:

- On a branch the watcher prepared, the watcher's own commit of the copied prompt — `<scripts_dir>/autonomous-watcher.sh` → `THE COMMIT DECISION`.
- Everything before the fixes of a failed round of interactive tests, except an earlier round's fixes and their record: from a re-screened input edit to the commit of that round's list, every flip and every passed test included, one point, made by the flow host before this fork starts. Commit none of it here.
- Each finding's commit in those fixes, one closed without a fix included — `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` step 5.
- The dispatch-additions record of those fixes, where they owe one, after the round's last fix — `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- Everything after them, from the next round of tests to the end-of-run fixes, the flip of `E` and every later one included: one point, made by the flow host. Commit none of it here.

**User-review-fix flow**, in run order:

- The round's start, its fix planning, its fixes and its UI-test plan update, from a re-screened input edit and the ledger's creation to the flip of `RU`, every flip up to that one, the lessons ledger, each review round of the fix plan, every fix's commit and review file, and the committed UI-test plan included: one point, made by the flow host before the session goes on. Commit none of it here.
- The commits of the interactive tests, their fixes included — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` → `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`.
- The interactive tests' dispatch-additions record, where they owe one, before the flip of `R4` — `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- The flip of `R4`, the session's last commit — `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.6`.
- Everything after it, from the gates and their test fixes to the documentation phase, the closing steps and every later flip included: one point, made by the flow host. Commit none of it here.

Every point the session commits pushes in the same call as its commit. No failed push undoes a commit or is escalated.

---

## What this file does NOT redefine

Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`. Five changes apply: only E.3 runs, and it ends at the return to the calling command; Setup does not reset the dispatch count; the `findings:` line gives the three QA paths; Override G's PAUSE check follows the STOP check; and Override I writes the notes file.
