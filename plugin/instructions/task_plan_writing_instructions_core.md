# Task-plan writing loop — core (mode-free)

You are the **orchestrator** for the task-plan writing phase. Your job is to dispatch the `task-plan-writer`, `business-parity-reviewer`, `architecture-reviewer`, and `task-plan-reviewer` agents through one or more iterations, then hand the converged plan off. You do NOT draft the plan yourself and you do NOT review it yourself.

Do not read findings files, and do not echo agent output back verbatim. Pass paths between agents and summarize at the end.

> **You were dispatched via a mode fork — read that fork's binding table too.** This file supplies no mode-specific values.

---

## Resolved values

Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. **Path placeholders** (`<branch>`, `<prompt_path>`) resolve from `## Setup` in this file, which is this family's entry core. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory `init` writes the flow walker into, `flow-walker.sh` beside its `flows/` graphs. |
| `<parity_vocabulary>` | config value | `parity.referenceName` — the name of the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`. |

---

## Mode contract — bindings this file uses

The names below are Mode-contract **bindings**: this core states behaviour, and the fork you were dispatched via carries the values inline. `mode_contract.md` owns the mechanism and the full vocabulary. **None of these has a default here — an unbound binding is a stop condition** (mechanism rule (1)): halt and report rather than guessing a value.

| Binding | Used at | Meaning (short) |
|---|---|---|
| `<escalate>` | `## Setup` step 2 (task prompt missing); `## The walker` (a non-zero exit); the walker's `binding: <escalate>` line, acted on in `## Loop` step 5 and in `## UI-test-plan write loop` step 3; `## Stop conditions` entries 4–6 | This flow's path for halting and reporting an **agent/flow blocker**. Never used for a `<state_dir>/STOP` halt or the dispatch-cap halt — see `## Setup` step 3 and `## Safety contract`. |
| `<ask>` | the walker's `binding: <ask>` line, acted on in `## Loop` step 1 and `## UI-test-plan write loop` step 1 (a writer returns an `outcome` of `questions`); `## Stop conditions` entry 3 | This flow's clarification path — what to do when the flow **needs an answer before it can continue**. Distinct from `<escalate>`: an answer can bring the flow back. |
| `<terminal_handoff>` | the walker's `binding: <terminal_handoff>` line, acted on in `## Convergence` | What happens when both loops converge — present-and-stop, or emit-a-summary-and-fall-through. |
| `<existing_artifact_decision>` | `## Setup` step 5; `## The walker` → **Continuing a saved walk.** | How this flow decides what to do when a story index or a saved walk already exists on (re-)entry. |
| `<reentry_command>` | `## Setup` step 3 (STOP soft-fail at launch); `## Safety contract` step 1 (pre-dispatch STOP check) | The command named in a halt message ("… re-run X to continue"). |

`<branch>` and `<prompt_path>` resolve from `## Setup` below; an unresolved one means you have not read it, and is no stop condition.

---

## Setup (once per session)

1. **Determine branch:** `git branch --show-current` → `<branch>`.
2. **Paths.**

   | Artifact | Path |
   |---|---|
   | Task prompt (`<prompt_path>`) | `<state_dir>/task_prompts/<branch>_task_prompt.md` (if it is missing, halt and report via `<escalate>`) |
   | Story index output | `<state_dir>/story_plans/<branch>_story_plan.md` |
   | Per-task files output dir | `<state_dir>/task_plans/<branch>/` |
   | Plan-review findings folder | `<state_dir>/task_plan_reviews/<branch>/` |
   | Business-parity-review findings folder | `<state_dir>/business_parity_reviews/<branch>/` |
   | Architecture-review findings folder | `<state_dir>/architecture_reviews/<branch>/` |
   | Revision notes folder | `<state_dir>/plan_revisions/<branch>/` |
   | UI-test plan index output | `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` |
   | UI-test per-test files output dir | `<state_dir>/ui_test_plans/<branch>/` |
   | UI-test plan-review findings folder | `<state_dir>/ui_test_plan_reviews/<branch>/` |

3. **STOP file soft-fail at launch:** if `<state_dir>/STOP` exists, halt and report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.` Do NOT delete the STOP file yourself. Then stop. Never route this halt through `<escalate>`.
4. **Initialize safety counters:**
   - Run `echo 0 > <state_dir>/.dispatch_counter`. Keep the counter file out of commits, and never stage `<state_dir>/` as a directory.
   - `MAX_TOTAL_DISPATCHES = 40` — a backstop behind both loops' own caps. If you hit it, halt.
5. **If a story index already exists** at `<state_dir>/story_plans/<branch>_story_plan.md`, **or the fork's `<existing_artifact_decision>` weighs a saved walk** (as `## The walker` → **Continuing a saved walk.** describes), apply `<existing_artifact_decision>` — reading the story index briefly first where it exists (heading list + Phase 2 Readiness entries only — don't ingest the per-task files) — which decides between **proceed fresh** (write from scratch), **extend** (pass that instruction to the writer), **review** (send the existing draft back through its loop's gates, neither rewritten nor skipped), **continue** (a saved walk is continued where it stopped, as `## The walker` → **Continuing a saved walk.** states) and **skip** (this loop has nothing to do). A fork's decision may select **continue** whether or not a story index exists, because a writer can park before it writes one. Do not silently overwrite, and do not pick one yourself — this core supplies no default.
6. **Start or continue the walker.** **continue** issues no `start`: continue the saved walk as `## The walker` → **Continuing a saved walk.** states. Every other outcome picks `<entry>`: **proceed fresh** gives `plan_writer`; **extend** gives `plan_writer`, except where the answers being resumed were raised inside the UI-test-plan loop — by `` `ui-tests-plan-writer.questions` `` or at that loop's cap — which gives `ui_writer`, so the answers reach the writer whose loop parked. Where a saved walk parked at `<ask>` is usable, **continue** reaches the writer that parked instead, through the walker's `resume:` line; the exception is for a park at a loop's cap, which is a finished walk, and for a lost saved walk. **review** gives `plan_round` for the task-plan draft — whose fan-out passes skipped gates as usual — and `ui_review` for the UI-test-plan draft when the task-plan loop is skipped. **skip** gives `ui_writer`, or `convergence` when the UI-test-plan loop is also done or does not run. A fork's own resume rule that skips a loop, or that reviews a draft, maps the same way. Issue `## The walker`'s `start` form with that entry and act on what it prints.

---

## The walker — routing is its, judgement is yours

**The walker owns the next node, the counters, the cap and what escalates; the orchestrator owns dispatching, passing the verdict back, applying the bindings and composing prompts under the dispatch discipline, `context_notes:` included.** Never work out the next step from this file's prose.

**The three forms.** Run each from the checkout root as one literal command, every placeholder replaced by its plain value — never wrapped, piped, redirected or built by substitution:

```
bash <scripts_dir>/flow-walker.sh start --flow task_plan_writing --branch <branch> --entry <entry>
bash <scripts_dir>/flow-walker.sh next --flow task_plan_writing --branch <branch> --node <node> --outcome <outcome> --findings <findings_file>
bash <scripts_dir>/flow-walker.sh current --flow task_plan_writing --branch <branch>
```

Pass `--node` — the `node:` of the block whose dispatch returned — with every outcome but `answered`. `<findings_file>` is `` `business-parity-reviewer.findings_file` ``, `` `architecture-reviewer.findings_file` `` or `` `task-plan-reviewer.findings_file` `` on an `outcome` of `PASS` or `FAIL` from that plan gate (`business_parity_review`, `architecture_review`, `plan_review`), and `` `ui-tests-plan-reviewer.findings_file` `` on an `outcome` of `FAIL` from `ui_review`; pass `--findings` with no other outcome.

**`<outcome>`, from the agent's return.** Read the return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states, against the fields the section for `node:` reads for that outcome. `--outcome` is the return object's `outcome`, and `answered` for an answer that came back through `<ask>`. A return that fails that check takes **A dispatch that did not return** below; on its third consecutive failure for the same node, pass `--outcome error` (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`).

**Acting on what it prints:**

- **`action: dispatch`** — one block is one dispatch; **several blocks are one set** — a round's due gates (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`) — so apply `## Safety contract` to each, send the set as that section states, and record each return with `next` as it is read, in any order. For each block, dispatch `agent:` with the block of the section `node:` names: `plan_writer` → `## Loop` step 1, `business_parity_review` → step 2, `architecture_review` → step 3, `plan_review` → step 4, `ui_writer` → `## UI-test-plan write loop` step 1, `ui_review` → its step 2. `prompt:` picks the writer's first-iteration (`initial`) or revision block. `arg.iteration:` fills a gate's `iteration: <iteration>` and, on a writer revision, the revision note's `<iteration>`; on a writer's initial or extend dispatch it fills nothing in the prompt and is the round a fork's pause commit names. `arg.review_mode:` fills `review_mode: <review_mode>`. The `arg.findings_file:` values, in printed order joined by `, `, fill `<findings_files>` on a `plan_writer` revision; `ui_writer`'s one fills `<findings_file>`. Then pass the return back with `next`.
- **`action: wait`** — the set is still out: its `pending:` lines name the gates whose returns are not recorded. Nothing to dispatch; record the next return as it is read.
- **`action: binding`** — apply the binding its `binding:` line names, as the section for `node:` states: `<ask>` and `<escalate>` there, `<terminal_handoff>` at `## Convergence`. Its `held:` lines name every gate whose `error` or `blocker` outcome the walker held until the set was in; `<escalate>` carries them all.
- **`refused: <gate> attempt <n> of 3: <reason>`** — that gate's round file failed the check (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The Must Fix entry`) and its return recorded nothing. On `action: wait`, keep recording the other gates' returns. On `action: dispatch`, send the printed set as usual; each reviewer replaces its own round file.
- **`skip: <node> skipped`** on either action — a gate passed with no dispatch; note it for `## Convergence`. **`ledger: <id>`** — the fork's to act on, and a no-op where no ledger is kept. **`round: <n> <PASS|FAIL>`** — the fork's to act on, and a no-op where no fork acts on it.

**Continuing a saved walk.** This runs where `<existing_artifact_decision>` weighs a saved walk: issue the `current` form first, because it is read-only. Read what it prints:

- `action: dispatch` — a dispatch was pending when the last session ended: continue by acting on the printed action exactly as **`action: dispatch`** above states — `## Safety contract` first, then the dispatch; a pending set re-prints only its gates with no recorded outcome, and those are dispatched as a set — and act on its `skip:` and `ledger:` lines too, because a printed-again `ledger:` line is the fork's to make harmless. Issue no `start`: the counter and every `review_<n>` series carry on.
- `binding: <ask>` — a writer's `questions` outcome parked the walk: continue only where the answers to that park reach this session through `<ask>`'s channel. Pass `answered`, then dispatch the writer the walker prints, with the answers appended as `## Loop` step 1 states; the walker's `resume:` line names that writer, and its prompt variant is the one the writer parked on. Without the answers the walk is not continued.
- any other `binding:` — the walk finished: `<terminal_handoff>`, or `<escalate>` at a cap, an `error` or a `blocker`. It is **not** continued, and nothing it printed is acted on again.
- exit 1 — no walk of this flow is saved for this branch: that is the answer, **not** a blocker, and the decision falls back to its other cases.

A saved walk is **unusable**, whatever `current` printed, when the artifact its pending action works on is absent: the story index, for `business_parity_review`, `architecture_review`, `plan_review`, a `plan_writer` whose `prompt:` is `revision` and a `ui_writer` whose `prompt:` is `initial`; the UI-test index, for `ui_review` and a `ui_writer` whose `prompt:` is `revision`; and every `arg.findings_file` of any revision. Check each with a plain `ls` of its `## Setup` step 2 path. An unusable walk is treated exactly as exit 1. Whether a plan file is committed never makes a walk usable or unusable, nor a loop converged: the fork's durable record decides convergence.

A fork may name further conditions under which a saved walk is not used. Where the fork keeps a durable record of progress, that record wins over the saved walk.

**A non-zero exit is a blocker** — except `current`'s exit 1 under **Continuing a saved walk.**, which is an answer; its exit 2 still is a blocker: route it through `<escalate>` with the walker's `flow-walker:` line, or `bash`'s own line where the script is absent. **A dispatch that did not return** (an API overload, a dropped connection) is not an outcome: record every return of the set that did come back first, then issue `current`, which re-prints the pending action — of a set, only its gates still pending — and dispatch again. A return that fails `## Reading a return`'s check is handled the same way and records nothing, until its third consecutive failure for the same node, which is passed as `--outcome error`; the `<escalate>` that follows names the agent and the check that failed. `current` is also how you recover the pending action after an auto-compaction, and how a (re-)entry finds a saved walk.

---

## Safety contract — applies before EVERY Agent dispatch

Before you spawn any writer or reviewer agent (`task-plan-writer`, `business-parity-reviewer`, `architecture-reviewer`, `task-plan-reviewer`, `ui-tests-plan-writer`, `ui-tests-plan-reviewer`):

1. **STOP file check.** Run `ls <state_dir>/STOP 2>/dev/null`. If it exists, halt:
   - Report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.`
   - Do NOT delete the STOP file yourself.
   - Stop the session. Never route this halt through `<escalate>`.
2. **Increment counter.** Run `cat <state_dir>/.dispatch_counter 2>/dev/null || echo 0` to read the current count, add 1 to get `total_dispatches`, then run `echo <total_dispatches> > <state_dir>/.dispatch_counter` to persist. **Issue these as two separate, plain commands exactly as written** — do NOT fold them into a single `{ …; }` brace group, and do NOT use command substitution (`n=$(cat …)`) or arithmetic expansion (`$((n+1))`) in a one-liner. Always re-read the count from disk. If `total_dispatches > MAX_TOTAL_DISPATCHES`, halt:
   - Report: `Halted: exceeded MAX_TOTAL_DISPATCHES (<N>). Dispatches ran past both loops' 5-revision caps, so this is a re-dispatch runaway rather than non-convergence. Inspect the story index <state_dir>/story_plans/<branch>_story_plan.md (and per-task files under <state_dir>/task_plans/<branch>/) and the latest findings under <state_dir>/task_plan_reviews/<branch>/. If the story index has a `## Rejected findings` section, read it first.`
   - Stop the session. (This flow's cap halt is a plain report + stop, not an escalation — it does not park and does not wait for an answer.)
3. **Print heartbeat** — one short line before the dispatch: the walker's `heartbeat:` value with `<total_dispatches>` replaced by the count step 2 persisted. Its shape:

   ```
   [plan-write · iter <i>] → <agent_name>  (#<total_dispatches>)
   ```

   Example: `[plan-write · iter 0] → task-plan-writer  (#1)`
4. **Compose the prompt — knowledge, not conclusions.** The dispatch prompt is exactly the block its governing instruction defines, plus at most the sanctioned `context_notes:` line. What may and may not go in it, and the record you owe for anything you added, are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` — **read that file once at session start; it binds every dispatch you make.**

**A set.** For a printed set, run steps 1–3 once per block, in printed order, and compose each block's prompt under step 4, before anything goes out; a halt at any block sends none of the set. Then send every dispatch of the set in **one message**, as foreground `Agent` calls and never with `run_in_background`, so they run concurrently. Do not send the next action until every return of the set is recorded.

---

## Loop

This loop's routing, its revision counter and its cap are the walker's (`## The walker`). **For the three plan gates of this loop (steps 2–4), a gate's `iteration:` is the round number the walker prints**, not the loop counter the heartbeat's `iter` shows. Every plan gate writes its round file on `PASS` and `FAIL` alike (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`).

### 1. Spawn `task-plan-writer`

First iteration prompt:

```
Write the task plan.
Branch: <branch>
Task prompt: <prompt_path>
Outputs: story index at <state_dir>/story_plans/<branch>_story_plan.md and per-task files at <state_dir>/task_plans/<branch>/task_<N>_plan.md
```

Or, for revision iterations:

```
Revise the task plan per findings at <findings_files>.
Revision note: <state_dir>/plan_revisions/<branch>/task_plan_revision_<iteration>.md
Story index: <state_dir>/story_plans/<branch>_story_plan.md
Per-task files: <state_dir>/task_plans/<branch>/
```

The writer revises per `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The writer's revision`.

On an `outcome` of `returned`, note `` `task-plan-writer.story_file` ``, `` `task-plan-writer.task_files_dir` `` and `` `task-plan-writer.tasks_count` `` for the hand-off; do not read the files themselves. **When `phases.parity` is `true` in `devscene.config.json`**, also note `` `task-plan-writer.parity_exclusions` ``, which is **optional** — each item an excluded or deferred `<parity_vocabulary>` behaviour with its authorising task-prompt line or `TODO: @claude` marker — for the convergence summary; it is the writer's own return, not the plan files, so path-only discipline holds, and absent or empty means none. When `phases.parity` is `false` the writer returns no such field and you do not ask for one.

On an `outcome` of `questions`, pass `questions`; on the walker's `binding: <ask>`, **stop and route each `` `task-plan-writer.questions` `` item through `<ask>` verbatim**. If an answer comes back, pass `answered` and dispatch the writer the walker then prints with each answer appended to the prompt between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. Do not invent answers.

### 2. Business-parity review (plan-review mode)

Dispatch `business-parity-reviewer` in **plan-review mode** (same arg names as the architecture step):

```
story_path: <state_dir>/story_plans/<branch>_story_plan.md
task_files_dir: <state_dir>/task_plans/<branch>/
prompt_path: <prompt_path>
findings_folder: <state_dir>/business_parity_reviews/<branch>/
iteration: <iteration>
review_mode: <review_mode>
revision_note: <state_dir>/plan_revisions/<branch>/task_plan_revision_<iteration>.md
```

(The reviewer creates `<state_dir>/business_parity_reviews/<branch>/` itself with its first round file — do NOT `mkdir -p` here.)

Pass its `outcome` back as step 5 states.

### 3. Architecture review (plan-review mode)

Dispatch `architecture-reviewer` in **plan-review mode** (same arg names as `task-plan-reviewer`):

```
story_path: <state_dir>/story_plans/<branch>_story_plan.md
task_files_dir: <state_dir>/task_plans/<branch>/
prompt_path: <prompt_path>
findings_folder: <state_dir>/architecture_reviews/<branch>/
iteration: <iteration>
review_mode: <review_mode>
revision_note: <state_dir>/plan_revisions/<branch>/task_plan_revision_<iteration>.md
```

(The reviewer creates `<state_dir>/architecture_reviews/<branch>/` itself with its first round file — do NOT `mkdir -p` here.)

Pass its `outcome` back as step 5 states.

### 4. Spawn `task-plan-reviewer`

(The reviewer creates `<state_dir>/task_plan_reviews/<branch>/` itself with its first round file — do NOT `mkdir -p` here.)

```
story_path: <state_dir>/story_plans/<branch>_story_plan.md
task_files_dir: <state_dir>/task_plans/<branch>/
prompt_path: <prompt_path>
findings_folder: <state_dir>/task_plan_reviews/<branch>/
iteration: <iteration>
review_mode: <review_mode>
revision_note: <state_dir>/plan_revisions/<branch>/task_plan_revision_<iteration>.md
```

### 5. Parse the reviewer's return

Pass each gate's `outcome` — this step's, step 2's and step 3's — to the walker with its `--node` **and** its `findings_file` (`` `task-plan-reviewer.findings_file` ``, `` `business-parity-reviewer.findings_file` ``, `` `architecture-reviewer.findings_file` ``), as `## The walker` maps it, in the order the returns are read, and act on the last call's print, including a `round:` and a `ledger:` line. On a `binding: <escalate>`, `<escalate>` carries every line the walker printed after `node:` — on a cap, the open gates and the findings files included; where they include an `evidence:` line for the story index's `## Scope register`, also name the rows whose `Disposition` is **in dispute** — the walker names the section, and which rows are in dispute is your judgement.

---

## UI-test-plan write loop

The walker routes this loop as it routes `## Loop`, with its own revision counter. Apply the safety contract before every dispatch.

### 1. Spawn `ui-tests-plan-writer`

**A seeded `P2`.** The walker's `skip: ui_writer skipped`, with `ui_test seeded-skipped`, means the ledger already held `P2` `[-]` when the loop was reached: no plan is written and no reviewer is dispatched, and neither is owed. `P2` is already resolved and is never flipped (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.5 Who flips`). Report it never in the `no_ui` wording and never with a writer's `reason`, because no writer ran.

First iteration prompt:

```
Write the UI-test plan.
Branch: <branch>
Inputs: task prompt <state_dir>/task_prompts/<branch>_task_prompt.md, story index <state_dir>/story_plans/<branch>_story_plan.md, per-task files <state_dir>/task_plans/<branch>/
Outputs: index <state_dir>/ui_test_plans/<branch>_ui_test_plan.md and per-test files <state_dir>/ui_test_plans/<branch>/ui_test_<N>.md
```

Or, for revision iterations:

```
Revise the UI-test plan per findings at <findings_file>.
Index: <state_dir>/ui_test_plans/<branch>_ui_test_plan.md
Per-test files: <state_dir>/ui_test_plans/<branch>/
```

On an `outcome` of `returned`, note `` `ui-tests-plan-writer.ui_test_index` ``, `` `ui-tests-plan-writer.ui_test_files_dir` `` and `` `ui-tests-plan-writer.tests_count` `` for the hand-off; do not read the files themselves.

**No-UI short-circuit.** On an `outcome` of `no_ui` (the writer wrote no plan because the branch renders no interactively-testable UI), pass `no_ui`: there is no plan to review, and the walker dispatches no reviewer. Note the no-UI outcome and `` `ui-tests-plan-writer.reason` `` for the hand-off. Do **not** treat the absent index as an error.

On an `outcome` of `questions`, pass `questions`; on the walker's `binding: <ask>`, **stop and route each `` `ui-tests-plan-writer.questions` `` item through `<ask>` verbatim** (same handling as the task-plan-writer). If an answer comes back, pass `answered` and dispatch the writer the walker then prints with each answer appended to the prompt between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. Do not invent answers.

### 2. Spawn `ui-tests-plan-reviewer`

Dispatch the `ui-tests-plan-reviewer` once per iteration. `ui_review` is not a round gate: its `iteration:` is the walker's `arg.iteration:`, the next free `review_<n>.md` index in `<state_dir>/ui_test_plan_reviews/<branch>/`. Give it:

```
ui_test_index: <state_dir>/ui_test_plans/<branch>_ui_test_plan.md
ui_test_files_dir: <state_dir>/ui_test_plans/<branch>/
prompt_path: <state_dir>/task_prompts/<branch>_task_prompt.md
findings_folder: <state_dir>/ui_test_plan_reviews/<branch>/
iteration: <iteration>
```

(The reviewer creates `<state_dir>/ui_test_plan_reviews/<branch>/` itself and saves a file on every review, by `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## The saving rule` — do NOT `mkdir -p` here.)

### 3. Parse the reviewer's return

Pass the reviewer's `outcome` to the walker — with `` `ui-tests-plan-reviewer.findings_file` `` as `<findings_file>` on an `outcome` of `FAIL` only — and act on what it prints, including a `ledger:` line, as `## Loop` step 5 states. Do not pass the file a `PASS` names: no loop acts on it.

---

## Convergence

The flow has converged when the walker printed `binding: <terminal_handoff>`. Its `report: <key> <value>` lines select among the facts below:

- `business_parity_review skipped` — `phases.parity` is `false`: a skipped gate is **not** a converged gate, so the hand-off reports none.
- `ui_test passed`, `no_ui`, `qa-phase-off` or `seeded-skipped` — each selects exactly one variant of the UI-test bullet below.
- A key with no `report:` line was not walked by this walk, because `## Setup` step 6 entered past it: take that fact from what step 5 or the fork's resume rule established. A continued walk prints the keys an earlier session recorded, and a **review** entry at `ui_review` records no task-plan gate.

**Write the dispatch-additions record.** This loop has no phases, so it has exactly one write point: if either loop above owes a block under `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format`, run that file's record step **once here, before the hand-off** — it owns where the record is written, what a block contains and how it is committed. It is best-effort and never a gate: a failure there is logged and this loop hands off unchanged.

At that point hand off via `<terminal_handoff>`. Carry these facts into the hand-off — they are what it reports. Every value comes from a writer's own return: **do not paste either plan's content**, and do not open the plan files to produce them.

- `` `task-plan-writer.tasks_count` ``.
- The story-index path, `` `task-plan-writer.story_file` `` (`<state_dir>/story_plans/<branch>_story_plan.md`), and the per-task directory, `` `task-plan-writer.task_files_dir` `` (`<state_dir>/task_plans/<branch>/`).
- **When `phases.parity` is `true`: every excluded or deferred `<parity_vocabulary>` behaviour the writer reported** in `` `task-plan-writer.parity_exclusions` `` — each with its authorising task-prompt line (for an explicit exclusion) or its entry-point `// TODO: @claude add a follow up task for this: …` marker location (for a deferral) — so omissions are visible at review. If that field is absent, state that no `<parity_vocabulary>` behaviours were excluded or deferred. When `phases.parity` is `false` there is no such field and the hand-off carries nothing on this line.
- The UI-test-plan index path, `` `ui-tests-plan-writer.ui_test_index` `` (`<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`), the per-test directory, `` `ui-tests-plan-writer.ui_test_files_dir` `` (`<state_dir>/ui_test_plans/<branch>/`), and `` `ui-tests-plan-writer.tests_count` `` — **or**, when that writer returned an `outcome` of `no_ui`, the no-UI variant instead: the branch renders no interactively-testable UI, so **no UI-test plan was written and QA will be skipped**, with `` `ui-tests-plan-writer.reason` ``. In that case there is no UI-test index or per-test directory to report. **When `phases.qa` is `false`** the loop never ran at all: report that this project has no QA phase enabled, so no UI-test plan was written — again with no index or per-test directory to report. **Or**, fourth, when the loop never ran because the ledger already held `P2` `[-]`, the seeded variant instead, worded `ui_test: skipped — P2 was seeded [-] when the ledger was created` — likewise no index, no per-test directory and no `` `ui-tests-plan-writer.tests_count` ``. Report exactly one of the four, and keep the fourth distinct from the second: it is never reported in the `no_ui` wording and never carries `` `ui-tests-plan-writer.reason` ``, because no writer ran.
- The mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it (including its `none` form, which is a normal outcome). This one value is **yours**, not a writer's: `<N>` is your own count of the blocks you wrote at the record step above.
Whether the flow stops at the hand-off or falls through past it is `<terminal_handoff>`'s to state — not yours to decide.

---

## Stop conditions

- **STOP file present** at `<state_dir>/STOP` — halt as `## Safety contract` step 1 words it, never through `<escalate>`.
- **`total_dispatches > MAX_TOTAL_DISPATCHES`** — halt as `## Safety contract` step 2 words it, never through `<escalate>`.
- Either writer returns an `outcome` of `questions` → stop and route each item of `` `task-plan-writer.questions` `` or `` `ui-tests-plan-writer.questions` `` verbatim through `<ask>`; the flow continues only once an answer comes back.
- The walker printed `binding: <escalate>`, or exited non-zero → `<escalate>`, carrying what it printed and the in-dispute rows `## Loop` step 5 names.
- A writer returns an `outcome` of `blocker` → `<escalate>` at once, carrying `` `task-plan-writer.blocker` `` or `` `ui-tests-plan-writer.blocker` ``.
- A gate returns an `outcome` of `blocker` → pass `blocker` to the walker as that gate's outcome, and keep `` `business-parity-reviewer.blocker` ``, `` `architecture-reviewer.blocker` ``, `` `task-plan-reviewer.blocker` `` or `` `ui-tests-plan-reviewer.blocker` `` for the escalation; a return from any node that fails `## The walker`'s routing check three consecutive times → pass `error` as that node's outcome. Either way `<escalate>` follows when the walker prints its binding — for a gate, the held binding after the set.

---

## What you must NOT do

- Do NOT read the contents of `<state_dir>/task_plan_reviews/<branch>/review_*.md`, `<state_dir>/business_parity_reviews/<branch>/review_*.md`, `<state_dir>/architecture_reviews/<branch>/review_*.md`, or `<state_dir>/ui_test_plan_reviews/<branch>/review_*.md`, or the revision notes under `<state_dir>/plan_revisions/<branch>/`. Path-only.
- Do NOT read the story index, per-task files, UI-test index, or per-test file content to verify quality. The reviewer's PASS is the contract.
- Do NOT edit the story index, per-task files, UI-test index, or per-test files directly. Dispatch the relevant writer.
- Do NOT decide for yourself what happens after `## Convergence`. That section states the facts the hand-off carries; `<terminal_handoff>` states what the flow does with them. Do not add a gate the binding does not state, and do not skip one it does.
- Do NOT run a section that uses a binding your fork has not bound: halt and report. An unresolved path placeholder is different: go and read your entry core's `## Setup`.
- Do NOT edit `<state_dir>/.flow_walker_state`. It is the walker's.
- Do NOT call `next` for a dispatch that did not return — issue `current` instead (`## The walker`).
- Do NOT send a set's dispatches with `run_in_background`, one per message, or before every block's safety-contract steps ran.
- Do NOT add anything to a dispatch prompt beyond what its governing instruction defines and the one sanctioned `context_notes:` line. The rule — **Knowledge, not conclusions** — and the record you owe for every addition are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md`.
