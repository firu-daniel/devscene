# Autonomous task-plan writing loop

Autonomous variant. Run `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_core.md` verbatim by reference, with the bindings below and the overrides that follow them.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`) resolve from the core's `## Setup`. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, spelled as the literal path it resolves to in the wrapper invocations below. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts this file invokes by path live in. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<parity_vocabulary>` | config value | `parity.referenceName` — the name of the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`; when it is `false` the writer reports no parity exclusions, the convergence summary carries none, and the parity clause of `## Ask-vs-assume policy` does not apply. |

---

## Mode contract — bindings

One row per binding declared in `task_plan_writing_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **Park and yield (headless) / surface live (manual).** Stated in full in ``### `<escalate>` / `<ask>` — the headless clarification reroute`` below. It does **not** reach the `<state_dir>/STOP` halts or the `MAX_TOTAL_DISPATCHES` cap halt. |
| `<ask>` | **The same park-and-yield reroute, triggered by a writer's `outcome` of `questions`.** Stated in full in the same subsection below. |
| `<existing_artifact_decision>` | A usable saved walk is continued first; otherwise take the cases of `## Override 2 — resumability` below. Never ask. |
| `<reentry_command>` | `/devscene:branch-start-plan-autonomous` |
| `<terminal_handoff>` | **No approval gate — emit the convergence summary and fall straight through.** Stated in full in ``### `<terminal_handoff>` — no approval gate`` below. |

### `<escalate>` / `<ask>` — the headless clarification reroute

Both bindings resolve to the **same** file-based channel and differ only in what triggers them. `<ask>` fires when the `task-plan-writer` (or `ui-tests-plan-writer`) returns an `outcome` of `questions`. `<escalate>` fires when the flow is genuinely blocked — a missing task prompt, a review loop that did not converge, an agent's `outcome` of `blocker`, or a return the core passed as `error` after its third failed check — and for a blocker you first apply the **`## Ask-vs-assume policy`** below, which this file owns: a question file is written only when that policy says *ask*. Either way the behavior depends on the **entry point** the planner was invoked from (see `/devscene:branch-start-plan-autonomous` for the two entry points):

- **Headless / watcher entry point:** write **every** blocking question or blocker of this park into **one** self-contained `<state_dir>/clarifications/<branch>/question_<n>.md` in the format defined in `## Clarification channel — file format` below — naming the raising agent/phase, the latest findings path wherever the core's site names one, and one `## Q<k>` section per concrete decision needed — one per item of `` `task-plan-writer.questions` `` or `` `ui-tests-plan-writer.questions` `` on an `<ask>` — emit a one-line `PARKED: <branch> — N question(s) at <state_dir>/clarifications/<branch>/` to the run log, then **truly stop and yield — end the session.** Do NOT spin, poll, sleep-loop, or re-dispatch waiting for an answer. The watcher detects this exit plus the unanswered `question_<n>.md`, marks the run `parked`, and resumes it once every top-level question file has its `answer_<n>.md` (Override 2(a) consumes the answers on re-entry).
- **Manual / interactive entry point:** surface the writer's `questions` items — or the blocker — **live** for inline answering, exactly as a supervised flow does (unchanged): stop, surface them to the user verbatim, and dispatch the writer again with the answers appended once they reply. **No files are written** — the file-based channel is the headless behavior only.

**Neither binding reaches a `<state_dir>/STOP` halt or the cap halt.**

### `<terminal_handoff>` — no approval gate

- When the core's `## Convergence` condition is met, the planning phase is **done**: proceed directly to implementation; do not pause or ask.
- First **emit a short convergence summary** to the run log: `` `task-plan-writer.tasks_count` ``, the story-index path (`<state_dir>/story_plans/<branch>_story_plan.md`), the per-task directory (`<state_dir>/task_plans/<branch>/`), **when `phases.parity` is `true`, any excluded or deferred `<parity_vocabulary>` behaviours the writer reported in `` `task-plan-writer.parity_exclusions` `` (each with its authorising task-prompt line or `TODO: @claude` marker; `none` if that field is absent)**, the UI-test index path (`<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`) and `` `ui-tests-plan-writer.tests_count` ``, and the mandatory `📌 Dispatch additions: …` disclosure line in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it (including its `none` form; `<N>` is your own count of the blocks you wrote at the core's `## Convergence` record step). Where one of these holds, emit its line in place of the UI-test index path and count:
  - the UI-test writer returned an `outcome` of `no_ui` — `ui_test: no-UI (QA skipped)`;
  - `phases.qa` is `false` — `ui_test: QA phase not enabled`;
  - the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped`) — `ui_test: skipped — P2 was seeded [-] when the ledger was created`, never with a writer's `reason`.

---

## Override 2 — resumability

This section is the `<existing_artifact_decision>` value the core's `## Setup` step 5 applies. On **(re-)entry**, before dispatching the writer, decide without asking, from four inputs: the saved walk, the flow-progress ledger's `## Planning` entries, pending clarification answers, and which drafts exist on disk. Mapped onto the outcomes that step names: **(a)** is **extend** (the pending questions + answers are passed to the writer), **(b)** is **skip**, or **review** for the UI-test-plan draft, **(c)** is **proceed fresh**, **(d)** is **review**, and the saved walk below is **continue**. Take the first that applies: the saved walk, then (a), (b), (d), (c).

**Saved walk first.** Apply the core's `## The walker — routing is its, judgement is yours` → **Continuing a saved walk.**: a walk it would continue is **continue**, unless this fork's ledger contradicts it. The walk is **not** used when:

- `P1` is `[x]` and the pending `node:` is in the task-plan loop: `plan_writer`, `business_parity_review`, `architecture_review`, `plan_review` or `plan_round` — a pending set prints its gates' blocks, and a held binding or a cap names a gate or `plan_round`;
- `P2` is `[x]` or `[-]` and the pending `node:` is `ui_writer` or `ui_review`;
- `P1` is `[ ]` and the pending `node:` is `ui_writer` or `ui_review`, **unless** the printed action carries `ledger: P1`: re-apply that flip as Override 5 states, then continue.

A walk that is not used falls through to (a)–(d) exactly as if none were saved; never delete or edit it. A walk parked at `<ask>` is continued only with case (a)'s answered pairs, consumed exactly as (a) states, every pair appended to the dispatch the walker prints after `answered` — **whether or not a story index exists**. A walk continued at a writer's `action: dispatch` — `node:` `plan_writer` or `ui_writer` — while case (a)'s answered pairs sit at the top level carries every such pair appended to that dispatch in the same way, as after a pause honoured between `answered` (or an **extend** `start`) and the writer's dispatch.

Decide as follows:

- **(a) Story index exists AND clarification answers are pending consumption.** If `<state_dir>/story_plans/<branch>_story_plan.md` exists AND answered pairs sit at the **top level** of `<state_dir>/clarifications/<branch>/` (not under `answered/`) — each `answer_<n>.md` beside its matching `question_<n>.md`, per the clarification-channel format below, and **every** such pair, which are the ones the resume prompt names — **resume the writer with every such question file and its answer appended** to its prompt, each file between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. Do NOT restart the loop from scratch and do NOT re-ask an answered question; a question the answers leave unaddressed is re-parked per the clarification-channel section, never assumed. Then continue the loop normally from that point. **A top-level answered pair whose `question_<n>.md` names an origin that opens `Phase G` (`Phase G gates`, `Phase G test-fix-plan-writer`, `Phase G architecture-reviewer gate`) is NOT appended to the `task-plan-writer` dispatch**: which Phase G pairs are consumed, and what the resumed phase does with the rest, is `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.**, in the implementation half. Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone. When only Phase G pairs are pending, this case does not fire, and the decision falls through to (b)/(d) exactly as when no clarification is pending. **A top-level answered pair whose `question_<n>.md` opens `Raised by: prompt-injection-reviewer (prompt-injection screen)` is NOT appended to any writer dispatch**: its answer was screened and decides nothing. Tell such a pair from its `question_<n>.md` alone, never by reading its answer. When only such pairs are pending — alone or with Phase G pairs — this case does not fire either. A re-ask is such a pair only when its original was a screen park: it carries the original `question_<k>.md` verbatim, origin included, so this case or G.0 reads it through that origin. **A top-level answered pair whose `question_<n>.md` names the origin `Phase B review questions` or `Phase C2 review questions` is NOT appended to any writer dispatch**: the implementation half's `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` passes it to the reviewer that raised it. Tell such a pair from its `question_<n>.md` alone, never by reading its answer. When only such pairs are pending — alone or with Phase G or screen pairs — this case does not fire either.
- **(b) `P1` is `[x]` and no clarification is pending.** Skip the task-plan write loop only when `P1` is `[x]`: a story index that exists and looks complete, committed or not, is never enough, because a first draft already carries a complete readiness list. The UI-test-plan loop follows the same rule:
  - `P2` is `[x]` or `[-]` — **skip** → `convergence`;
  - `P2` is `[ ]` and the UI-test index exists — **review**, sending the UI-test draft through review;
  - `P2` is `[ ]` and no UI-test index exists — **skip** → `ui_writer`.
- **(c) No story index exists.** Run the loop **fresh** (the writer's first-iteration prompt, exactly as in the core's `## Loop` step 1).
- **(d) `P1` is `[ ]`, the story index exists, no clarification is pending, and no saved walk is used.** Take the **review** outcome for the task-plan draft: send the draft back through review — never rewrite it, never skip it. A committed story index is reviewed exactly as an untracked one while `P1` is `[ ]`: a commit is never a convergence signal.

**This holds for every resume** — a pause, a park, an overload self-pause, and a re-entry with or without a saved walk: convergence is read from `P1` alone, never from whether a plan file is tracked.

**The round cap's counter.** It carries over only when **Saved walk first.** continues a walk; every `start` begins it at 0. The round files keep their numbers either way.

---

## Override 3 — commit the UI-test plan after it converges

**Trigger (when it fires).** Exactly when the core's **`## UI-test-plan write loop` converges with a plan written** — i.e. its step 3 read an `outcome` of `PASS` from the `ui-tests-plan-reviewer`. It runs **after** that PASS and **before** `<terminal_handoff>`'s fall-through to implementation. Run it once, at that single convergence point.

**When it does nothing.** No plan was written when the `ui-tests-plan-writer` returned an `outcome` of `no_ui`, when `phases.qa` is `false`, or when the walker skipped the loop because the ledger already held `P2` `[-]`: make no commit and raise no error; on `no_ui`, flip `P2` alone as Override 5 states.

**Commit mechanism (the `ui-test-plan` artifact kind).** Commit through the main checkout's copy of the wrapper — never a direct `git add` / `git commit` — spelled as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 states: `<MAIN_REPO>` and `<repo_root>` each written as the text they resolve to, with no `$` anywhere in the command. `--flip P2` makes this commit carry `P2`. The wrapper fixes the subject and the two paths it stages: the index `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` and the per-test detail dir `<state_dir>/ui_test_plans/<branch>/`. Issue the call once, alone:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ui-test-plan --flip P2 --push
```

Exit 3 (nothing to commit) is normal on a resumed run. Surface every other refusal, never retrying or bypassing it: the wrapper prints `error: <line>` on stdout and exits 1 (a refusal or a git failure), 2 (protected branch) or 4 (the branch moved or its ref could not be locked — nothing committed, and §1.6 lets the same call be issued again). An `index_sync: failed — …` line on exit 0 is a landed commit, not a refusal (§1.6). The push, after exit 0 or 3, is best-effort: its failure never fails the planning phase.

---

## Override 4 — commit the task plan after it converges

**Trigger (when it fires).** When the core's `## Convergence` condition is met — whichever way the UI-test-plan loop closed, its never having run included — after Override 3 where that one fires, and **before** `<terminal_handoff>`'s fall-through to implementation. Run it once. It has no do-nothing case: the story index always exists at convergence.

**Commit mechanism (the `task-plan` artifact kind).** Commit through the main checkout's copy of the wrapper — never a direct `git add` / `git commit` — spelled as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 states: `<MAIN_REPO>` and `<repo_root>` each written as the text they resolve to, with no `$` anywhere in the command. `--flip P3` makes this commit carry `P3`.

**Exact staging + commit.** The wrapper fixes the subject and the seven paths the kind stages, in this order, skipping an absent path with a warning:

- `<state_dir>/story_plans/<branch>_story_plan.md` — the story index
- `<state_dir>/task_plans/<branch>/` — the per-task detail dir (holds the `task_<N>_plan.md` files)
- `<state_dir>/task_plan_reviews/<branch>/` — the plan-review gate's round files, which it writes every round, `PASS` included (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`)
- `<state_dir>/business_parity_reviews/<branch>/` — the plan-mode parity gate's round files, likewise
- `<state_dir>/architecture_reviews/<branch>/` — the plan-mode architecture gate's round files, likewise
- `<state_dir>/plan_revisions/<branch>/` — the writer's revision notes
- `<state_dir>/ui_test_plan_reviews/<branch>/` — UI-test-plan-review findings, when any

`<state_dir>/*_point_reviews/` files are never committed. Issue the call once, alone:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact task-plan --flip P3 --push
```

Exit 3 (nothing to commit) is normal on a resumed run whose plan and `P3` flip already landed; where only the flip is missing, the same call commits the ledger alone. Surface every other refusal, never retrying or bypassing it: the wrapper prints `error: <line>` on stdout and exits 1 (a refusal or a git failure), 2 (protected branch) or 4 (the branch moved or its ref could not be locked — nothing committed, and §1.6 lets the same call be issued again). An `index_sync: failed — …` line on exit 0 is a landed commit, not a refusal (§1.6). The push, after exit 0 or 3, is best-effort: its failure never fails the planning phase.

---

## Override 5 — pause/resume + flow-progress ledger (planning half)

The mechanism — ledger schema, flip/commit contract, resume-from-ledger, pause protocol — is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` and is **not** restated here. This override names only the *planning-phase* points where it applies; the orchestrator fork's Override G owns the Implementation half.

**Create the ledger at Setup.** As the planner fork's **first Setup act** (during the core's `## Setup`, before the first `task-plan-writer` dispatch), create `<state_dir>/flow_progress/<branch>_progress.md` from the **task-engine template** (canonical-doc §1.3) and commit it with canonical-doc §1.6's creation call, `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger --push`, **idempotently**: if it already exists (a resume) read it, never reset it, and skip creation. The creation is **one write, one commit**, and that write:

- lays `P0` down `[x]` with one record line per `SAFE` pair the prompt-injection screen handed this session, per canonical-doc §1.4;
- writes the ledger's `## Run mode` block, its `phases:` and `remote-skipped:` lines;
- marks a `[-]`-eligible entry `[-]` rather than `[ ]` when the `phases.*` flag gating it is `false`, **or** the launch prompt's headless-run clause excludes it (recorded on the `remote-skipped:` line; it reaches `E`, never `P2`).

The block's shape, the three markers, the `[-]`-eligible set and the seeding rule are canonical-doc §1.3–§1.5's.

**Flip the `## Planning` entries** in canonical-doc §1.6's two forms — ride-on, a `--flip <entry-id>` on the carrying commit each bullet names, or, where no commit carries it, flip-alone: an edit of the ledger followed by one `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push` call; the walker prints the matching `ledger:` line for `P1` and `P2`. A `ledger:` line the walker prints again is re-applied; re-flipping an entry already `[x]` is harmless, through the wrapper's exit 3 (canonical-doc §1.6 → **Idempotency**):
- `P0` — on a launch that found the ledger already present and whose screen passed: append the record lines of any pairs it handed that are not yet recorded under `P0`, insert `P0` `[x]` as the first `## Planning` line where the ledger has none, and flip a `P0` found `[ ]` to `[x]`. When that edit changed the file, commit it with the §1.6 call, `--entry P0`, before the first `task-plan-writer` dispatch. `P0` is never `[-]` and never reverts.
- `P1` — when the walker prints `ledger: P1`, at the join of a round in which no gate that ran recorded `FAIL` — a gate passed by exclusion or skipped counts as passed. It rides on that round's `plan-round` commit, Override 6's `--flip P1` call.
- `P2` — flip when the core's `## UI-test-plan write loop` converges (the `ui-tests-plan-reviewer`'s `outcome` of `PASS`), riding on Override 3's `--flip P2` call, or short-circuits on the `ui-tests-plan-writer`'s `outcome` of `no_ui`, which commits no artifact: edit the ledger, then issue the flip-alone call, `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry P2 --push`. Never flip a `P2` seeded `[-]` at creation (canonical-doc §1.5).
- `P3` — rides on **Override 4**'s `--flip P3` call, after Override 3 has committed the UI-test plan and before `<terminal_handoff>`'s fall-through to implementation.

**Resume-from-ledger (planning).** Read the `## Planning` entries: on re-entry, if `P1` is `[x]` skip the task-plan loop; if `P2` is `[x]` **or `[-]`** skip the UI-test loop; if all three `## Planning` entries are **resolved — `[x]` or `[-]`** — planning is done — fall straight through to implementation (`<terminal_handoff>`). With `P1` and `P2` resolved and `P3` `[ ]`, the result is also `--entry convergence`: a finished `<terminal_handoff>` walk is never acted on again, Overrides 3 and 4 run again idempotently through exit 3, and Override 4's call carries the `P3` flip. Within `P1` or `P2`, the saved walk is the position the resume continues from, as canonical-doc §1.7 step 4 states. Skipping the task-plan loop starts the walker at the core's `## Setup` step 6 with `--entry ui_writer` — or with `--entry ui_review` where Override 2(b) finds `P2` `[ ]` and a UI-test index on disk, which is **review**, never a rewrite — and falling straight through with `--entry convergence`. A `[-]` is resolved, not pending (canonical-doc §1.7 step 2). The clarification-answer resume (Override 2(a)) still fires independently for the pairs case (a) consumes.

**Honoring a PAUSE during planning.** The core's `## Safety contract` checks `<state_dir>/STOP` before every dispatch; **immediately after** it, apply canonical-doc §2.2 — if `<state_dir>/PAUSE` is present, pause at the next clean tracked-tree boundary, applying §2.2's **Planning artifacts only** step with Override 6's path set and `--artifact plan-round-partial --round <n>`, `<n>` the `arg.iteration:` value the walker printed for the dispatch the pause interrupts — the round number, never the heartbeat's `iter`, which is the loop counter; then append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — planning`, and **end the session**. **For a set**, the PAUSE check runs **once**, after the first block's STOP check and before any block's counter increment, and `<n>` is the set's shared `arg.iteration:`. Where a PAUSE placed while the set is out is honoured, and where the walk resumes after it, is canonical-doc §2.2 → **A round's set.** and §2.3; this fork's commit at that point is Override 6's, with its path set and subject.

**Self-pause on API overload during planning.** When a `task-plan-writer` / reviewer dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and does **not** advance the `>= 5` convergence cap — the dead dispatch is **not** an outcome passed to the walker, and is re-issued from `bash <scripts_dir>/flow-walker.sh current …`, so the cap holds by construction — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (first commit through §2.5's **Planning artifacts only** step, with Override 6's path set and `--artifact plan-round-partial --round <n>`, `<n>` the `arg.iteration:` of the dispatch that died; then append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — planning (API overload)`, end the session). **For a set**, when some of its dispatches die and others return, re-dispatch only the dead gates — `current` prints exactly those — as one set; the three-strike count is of consecutive failures of that re-dispatch. What happens to the returned gates' results, what the partial commit takes and what a resume dispatches is canonical-doc §2.5 step 0; this fork binds only Override 6's path set, the `plan-round-partial` kind and `--round <n>`. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override 6 — commit each plan-review round

**Trigger (when it fires).** The walker printed a `round: <n> <PASS|FAIL>` line. Before acting on anything else that action printed — a writer dispatch, an `<escalate>` — commit the round, then push. `<n>` is the round number that line carries.

**Commit mechanism.** Spelled as Override 4's.

**Exact staging + commit.** The wrapper's `plan-round` artifact kind stages the planning path set — Override 4's first six paths, in that order, skipping an absent one with a warning — and commits it under `chore: Plan round <n> for <branch>`, the subject by which `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## Converging mode` finds the previous round. When the action carrying `round: <n> PASS` also carries `ledger: P1`, the call carries the flip in §1.6's ride-on form — issue it once, alone:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact plan-round --round <n> --flip P1 --push
```

A `FAIL` round issues the same call without `--flip`:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact plan-round --round <n> --push
```

Exit 3 (nothing to commit) is the normal outcome when `current` re-prints a `round:` line after a crash; the call pushes regardless. Every other `error:` line is surfaced as Override 4 states.

---

## Override 7 — record the plan writer's report

**Session-run planning only.** Under script-driven planning the run driver records the return, and no session runs this loop.

After each `task-plan-writer` return whose `outcome` is `returned` (the core's `## Loop` step 1), apply `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` → `## Recording a report` with `<agent>` = `task-plan-writer`, before the walker is told the outcome.

---

## Clarification channel — file format (canonical, single source of truth)

This section is the **one** authoritative definition of the async file-based clarification channel. The implementation fork (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings` → ``### `<escalate>` — the clarification reroute``) and the watcher (`<scripts_dir>/autonomous-watcher.sh`) both **reference this section** — they do not restate the format.

- **Directory:** `<state_dir>/clarifications/<branch>/`, inside the run copy, so each run copy has its own. The question, answer and archived files are **machine-local**: none is ever committed. The record that survives the run copy is Phase D's digest of each resolved pair, the committed `<state_dir>/clarification_digests/<branch>.md` (`${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md`).
- **Question file:** `question_<n>.md`, **one file per park**, holding every question that park raises, where `<n>` is a 1-based index unique across the **whole branch directory, its `answered/` archive included**, and never reused: take the next index above the highest `question_<n>.md` present in **either** location, never merely the next free name at the top level, and never overwrite an existing `question_<n>.md`. The prompt-injection screen (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md`) is a further writing site, and its park may span **one screen park plus one re-ask per original question file whose answer was flagged**, each its own `question_<n>.md` at its own index and each keeping its own origin; a launch with nothing but flagged answers writes only the re-asks. Each file is **self-contained**: it must carry enough context for the user to answer cold, with no access to the live session. It opens with which agent/phase raised the park (e.g. `task-plan-writer`, or `Phase A1.5 business-parity-reviewer`) and the latest findings path where one applies, then carries one `## Q<k> — <decision needed>` section per question, `<k>` counting from 1, each self-contained and stating at minimum:
  - why it is high-stakes / irreversible / unresolvable-from-source (per the ask-vs-assume policy below — a question is only written when the policy says *ask*),
  - the concrete decision needed and any options the run is choosing between.

  The file states the questions only and **names no answer channel** — no instruction to write `answer_<n>.md`, to run a command or to comment — because the same file reaches whoever answers through whichever channel they use, and each channel states its own answer form. An addressing hint, where one helps, is channel-neutral: *"Answer addressing each question by its `Q<k>` label."*
- **Answer file:** the user answers the whole park by dropping one sibling `answer_<n>.md` in the same directory. **Pairing is by index `<n>`** — `answer_3.md` answers `question_3.md`. Rulings address questions by `Q<k>`; a park of one question needs no label, and text addressed to no label answers every question in the park. A question the answer does not address stays open: the resumed run parks it again in a **new** question file, at the next index, rather than assuming.
- **Parks written before this layout:** several one-question files form one park; every rule here applies to them unchanged.
- **The run never deletes its own `question_<n>.md`.** It writes the question and yields; it does not clean up.
- **Consume-then-archive (single ordering contract for resume).** The watcher resumes a parked run only when **every** top-level `question_<n>.md` has its `answer_<n>.md`. It leaves every answered pair at the top level of `<state_dir>/clarifications/<branch>/` until the resumed run exits, and its resume prompt names every one of those answer files. **Only after** that exit does it move **every pair answered at the top level when that session launched** to `<state_dir>/clarifications/<branch>/answered/`, whether the launch was a park resume, a pause resume or a fresh launch; a pair written during the resumed session stays at the top level for the next resume. Who reads a pair depends on the origin its question file names:
  - **An origin that opens `Phase G`** — read only when the implementation half reaches Phase G, as `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** states. One archived unread before then is still found under `answered/` by G.0, which judges consumption from the committed index's `Park answer consumed:` line, not from where the pair sits.
  - **`Phase B review questions` or `Phase C2 review questions`** — read only when the implementation half re-enters Phase B or C2, through that core's `## Review questions — every one parks` → **A resumed session.** One archived unread before then is still found under `answered/`, its consumption judged from the review index's `Park answer consumed:` line the same way.
  - **`Raised by: prompt-injection-reviewer (prompt-injection screen)`** — appended to no writer in either flow: its answer was screened and decides nothing.
  - **Any other origin, task flow** — read through Override 2(a) above.
  - **Any other origin, user-review-fix flow** — the fix-plan phase's pairs are read through that flow's own Override 2(a) (`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`); a Phase `A`/`QA`/`D` pair is read only when the fix-implementation phase reaches the blocked item (`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md`, its **On resume** paragraph), and is archived unread when the session exits before then other than by a pause.

  An answer the prompt-injection screen flags `UNSAFE` is read by no flow — the screen removes it unread, moves its `question_<n>.md` under `answered/` when it sits at the top level, and re-asks that question verbatim at the next index, except where that question is itself a screen park, whose answer is removed with no re-ask (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## Edit and resume`). A run whose resumes make no progress is held by the watcher under the status `park_loop` until an operator clears it (the harness repository's `docs/watcher.md` §4).

---

## Ask-vs-assume policy

- **Low-stakes / reversible ambiguity:** make a reasonable **documented assumption** and proceed. Do NOT park. Record the assumption in the plan (a `> Assumption:` note in the per-task file of the task it binds, or in the story index `## Context` only when it binds every task) and surface it in the convergence summary so the user can correct it at review.
- **Park-and-ask only for:** high-stakes / irreversible / security choices, or — when `phases.parity` is `true` — business-logic parity the writer cannot resolve from the `<parity_vocabulary>` source. These go through the headless clarification reroute above.
- **`layer-implementer` applies this policy to its own unit** (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**), recording each assumption as an `**Assumption:** ` line under that unit's per-task file's `**Deviations from plan:**`, never in the story index, where the branch reviewers judge it against the diff; its `blocker` is this policy's *ask*.

Every assumption a plan writer makes is recorded in the story plan and rolled up in the Done summary.

---

## What this file does NOT redefine

Everything else is canonical in the core, and the heartbeat format, the caps and the phase gates in the planning graph the walker walks. Two additions apply: Override 5's PAUSE check follows the STOP check, and Override 7 records each `task-plan-writer` return before the walker is told its outcome.
