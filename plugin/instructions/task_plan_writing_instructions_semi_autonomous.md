# Semi-autonomous task-plan writing loop

Run `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_core.md` verbatim by reference, with the bindings below. Do not restate the Setup, the Safety contract, the writer/reviewer loop, the UI-test-plan loop, the stop conditions or the "What you must NOT do" list — they are canonical there.

**This fork is bound by the semi-autonomous planning entry point only.** The `/devscene:branch-start-plan-semi-autonomous` command is its sole reader. The family's other consumer — the autonomous planning fork, `task_plan_writing_instructions_autonomous.md` — binds the core directly and does not read this file. It does **not** serve the supervised planning entry point either: `/devscene:branch-start-plan` is entirely self-contained — its steps are inline and it reads no instruction file at all — so that flow consumes neither this fork nor the core.

---

## Resolved values

The two tokens below are neither Mode-contract **bindings** (`## Mode contract — bindings`, immediately below) nor ordinary **path placeholders** (`<branch>`, which resolves from the core's `## Setup` as every path placeholder this flow uses does): they resolve from the adopting repository's `devscene.config.json`, are declared here once, and after this table the body uses each one as an ordinary placeholder.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<parity_vocabulary>` | config value | `parity.referenceName` — the name of the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`; when it is `false` the writer reports no parity exclusions and the hand-off carries none. |

---

## Mode contract — bindings

One row per binding declared in `task_plan_writing_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**. The core supplies no defaults (`mode_contract.md` rule (1)), so these values are what complete it; both read orders converge on this pair of files and neither is complete alone (rule (2)).

**Values only.** No row below restates a loop step or a dispatch block. One value — `<terminal_handoff>` — is a procedure too long for a table cell and is stated in full in the subsection **of this same section**, immediately below the table; it is inline in this fork, not a pointer to a third file (rule (2)). That subsection is also the one place this fork restates text the core also carries — the core's `## Convergence` fact list, deliberately, and to be mirrored on change; see the `## Convergence` bullet below.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | Stop and surface the blocker, plus whatever path(s) the core's site names, to the user in your text output, then wait for direction. Do not continue. (For a cap stop — the common case — that is every findings path the walker printed on a `findings_file:` line for the closing round, plus the `summary:` line of its `binding: <escalate>` action, which for the task-plan loop's round cap names every gate open when it fired. Sites that name neither, such as the missing task prompt at `## Setup` step 2, an agent's `outcome` of `blocker`, or a return the core passed as `error` after its third failed check, report the blocker alone — for a plan gate, every blocker the walker's `held:` lines name.) |
| `<ask>` | Surface each item of the writer's `questions` — `` `task-plan-writer.questions` `` or `` `ui-tests-plan-writer.questions` `` — verbatim to the user in your text output and wait for their answer — the flow resumes in this same session, which is what distinguishes `<ask>` from `<escalate>`. (The verbatim-relay requirement, the re-dispatch-with-the-answers-appended rule and the do-not-invent prohibition are the core's, on its `## Loop` step 1 / `## UI-test-plan write loop` step 1 sites — not restated here.) |
| `<existing_artifact_decision>` | Ask the user which of **extend it / rewrite from scratch / stop (the existing plan is good)**. Their answer selects one of the core's Setup step 5 outcomes: "extend" → **extend**, "rewrite from scratch" → **proceed fresh**, "stop" → **skip**, which here ends the session. This row never selects **continue** or **review**: this mode keeps no flow-progress ledger, so a saved walk would have no durable record to be checked against and would become the only record of progress, which the walker's state must never be — the user, asked here, is that check. (What each outcome does, and the do-not-silently-overwrite / do-not-pick-one-yourself prohibitions, are the core's on that same step — not restated here.) |
| `<reentry_command>` | `/devscene:branch-start-plan-semi-autonomous` |
| `<terminal_handoff>` | **Present to user, then stop.** Stated in full in ``### `<terminal_handoff>` — Present to user`` below. |

### `<terminal_handoff>` — Present to user

Deliver the facts the core's `## Convergence` carries to the user, then stop:

1. Tell the user the task plan was written and reviewed clean — and the UI-test plan too, **unless** the UI-test writer returned an `outcome` of `no_ui` (no UI-test plan written; QA will be skipped — see below) or `phases.qa` is `false` (the loop never ran — see below).
2. Show them a short summary in your text output: number of tasks (`` `task-plan-writer.tasks_count` ``), the story-index path (`<state_dir>/story_plans/<branch>_story_plan.md`), the per-task directory (`<state_dir>/task_plans/<branch>/`). **When `phases.parity` is `true` in `devscene.config.json`, explicitly list any excluded or deferred `<parity_vocabulary>` behaviours the writer reported** in `` `task-plan-writer.parity_exclusions` `` — each with its authorising task-prompt line (for an explicit exclusion) or its entry-point `// TODO: @claude add a follow up task for this: …` marker location (for a deferral) — so omissions are visible to the user at review. If that field is absent, state that no `<parity_vocabulary>` behaviours were excluded or deferred; when `phases.parity` is `false` the writer returns no such field and there is nothing to report on this line. Then report the UI-test plan alongside it: the UI-test-plan index path (`<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`), the per-test directory (`<state_dir>/ui_test_plans/<branch>/`), and the test count (`` `ui-tests-plan-writer.tests_count` ``). **If the UI-test writer returned an `outcome` of `no_ui`**, say instead that the branch renders no interactively-testable UI, so **no UI-test plan was written and QA will be skipped** (give `` `ui-tests-plan-writer.reason` ``) — there is no UI-test index or per-test directory to report. **If `phases.qa` is `false`**, say instead that this project has no QA phase enabled, so no UI-test plan was written — again with no index or per-test directory to report. Report exactly one of the three. **Do not paste either plan's content** — they can open the indexes for the readiness lists and drill into the per-task / per-test files.
3. Name any **plan-review findings folder or revision-notes folder that exists** for this branch — `<state_dir>/task_plan_reviews/<branch>/`, `<state_dir>/business_parity_reviews/<branch>/`, `<state_dir>/architecture_reviews/<branch>/`, `<state_dir>/ui_test_plan_reviews/<branch>/`, `<state_dir>/plan_revisions/<branch>/` — as **uncommitted artifacts to include when they commit the plan**: no flow step on this path stages them, so a commit covering only the story index and the per-task files loses them at PR time. Check which of the five are present and list only those; where none exists, say nothing — an absent folder is a normal outcome, not a defect.
4. Tell them the next step: open the story index, review it (and any per-task / per-test files), and run `/devscene:branch-implement-plan-semi-autonomous` when ready — its QA phase will execute the UI-test plan during implementation.
5. Emit the mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it (including its `none` form, which is a normal outcome). `<N>` is your own count of the blocks you wrote at the core's `## Convergence` record step — producing it opens no file.

Then stop. Do not auto-proceed to implementation — the user must approve the plan first.

---

## What this fork does NOT redefine

- `## Setup (once per session)` — its steps and the `Artifact | Path` table that resolves every path this flow reads or writes. Canonical in the core.
- `## The walker — routing is its, judgement is yours` — the walker's forms, the outcome table and how its output is acted on. Canonical in the core.
- `## Safety contract — applies before EVERY Agent dispatch` — the `<state_dir>/STOP` check, the `.dispatch_counter` increment, `MAX_TOTAL_DISPATCHES` and the compose-the-prompt step, canonical in the core; the heartbeat format, canonical in the planning graph.
- `## Loop` — the task-plan writer/reviewer loop, steps 1–5 (`task-plan-writer`, the round's three gates dispatched as one set, the verdict parse), including every prompt and dispatch block, canonical in the core; the round node `plan_round`, which closes each round and holds the loop's round cap, canonical in the planning graph the walker walks.
- `## UI-test-plan write loop` — steps 1–3, including every prompt, every dispatch block and the **No-UI short-circuit** hand-off note, canonical in the core; the `no_ui` short-circuit and the `phases.qa` gate, canonical in the planning graph the walker walks.
- `## Convergence` — the condition both loops must meet, and the **owner** of the fact set the hand-off carries. Canonical in the core. `<terminal_handoff>` above carries a deliberate verbatim copy of those facts, because its value *is* the five-step body that delivers them (it names a slash command and states a gate the autonomous fork removes, so the core cannot hold it): a change to the core's fact list must be mirrored in that subsection.
- `## Stop conditions` and `## What you must NOT do`. Canonical in the core.

**Ownership.** This fork **binds** values; it never restates a body, and it is never cited by another fork. Anything that reads as *what to do* rather than *what a value is* belongs in the core (`mode_contract.md` rules (3) and (5)) — the one exception being `<terminal_handoff>`, whose value *is* a procedure the core is forbidden to contain: it names a slash command and states a gate the autonomous fork removes.
