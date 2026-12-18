# Semi-autonomous task-plan writing loop

Run `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_core.md` verbatim by reference, with the bindings below.

---

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`. `<branch>` and every other path placeholder resolve from the core's `## Setup`.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<parity_vocabulary>` | config value | `parity.referenceName` — the name of the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`; when it is `false` the writer reports no parity exclusions and the hand-off carries none. |

---

## Mode contract — bindings

One row per binding declared in `task_plan_writing_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | Stop and surface the blocker, plus whatever path(s) the core's site names, to the user in your text output, then wait for direction. Do not continue. (For a cap stop, that is every findings path the walker printed on a `findings_file:` line for the closing round, plus the `summary:` line of its `binding: <escalate>` action, which for the task-plan loop's round cap names every gate open when it fired. Sites that name neither, such as the missing task prompt at `## Setup` step 2, an agent's `outcome` of `blocker`, or a return the core passed as `error` after its third failed check, report the blocker alone — for a plan gate, every blocker the walker's `held:` lines name.) |
| `<ask>` | Surface each item of the writer's `questions` — `` `task-plan-writer.questions` `` or `` `ui-tests-plan-writer.questions` `` — verbatim to the user in your text output and wait for their answer — the flow resumes in this same session, which is what distinguishes `<ask>` from `<escalate>`. |
| `<existing_artifact_decision>` | Ask the user which of **extend it / rewrite from scratch / stop (the existing plan is good)**. Their answer selects one of the core's Setup step 5 outcomes: "extend" → **extend**, "rewrite from scratch" → **proceed fresh**, "stop" → **skip**, which here ends the session. This row never selects **continue** or **review**. |
| `<reentry_command>` | `/devscene:branch-start-plan-semi-autonomous` |
| `<terminal_handoff>` | **Present to user, then stop.** Stated in full in ``### `<terminal_handoff>` — Present to user`` below. |

### `<terminal_handoff>` — Present to user

Deliver the facts the core's `## Convergence` carries to the user, then stop:

1. Tell the user the task plan was written and reviewed clean — and the UI-test plan too, **unless** the UI-test writer returned an `outcome` of `no_ui` (no UI-test plan written; QA will be skipped — see below) or `phases.qa` is `false` (the loop never ran — see below).
2. Show them a short summary in your text output: number of tasks (`` `task-plan-writer.tasks_count` ``), the story-index path (`<state_dir>/story_plans/<branch>_story_plan.md`), the per-task directory (`<state_dir>/task_plans/<branch>/`). **When `phases.parity` is `true` in `devscene.config.json`, explicitly list any excluded or deferred `<parity_vocabulary>` behaviours the writer reported** in `` `task-plan-writer.parity_exclusions` `` — each with its authorising task-prompt line (for an explicit exclusion) or its entry-point `// TODO: @claude add a follow up task for this: …` marker location (for a deferral). If that field is absent, state that no `<parity_vocabulary>` behaviours were excluded or deferred; when `phases.parity` is `false` the writer returns no such field and there is nothing to report on this line. Then report the UI-test plan alongside it: the UI-test-plan index path (`<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`), the per-test directory (`<state_dir>/ui_test_plans/<branch>/`), and the test count (`` `ui-tests-plan-writer.tests_count` ``). **If the UI-test writer returned an `outcome` of `no_ui`**, say instead that the branch renders no interactively-testable UI, so **no UI-test plan was written and QA will be skipped** (give `` `ui-tests-plan-writer.reason` ``) — there is no UI-test index or per-test directory to report. **If `phases.qa` is `false`**, say instead that this project has no QA phase enabled, so no UI-test plan was written — again with no index or per-test directory to report. Report exactly one of the three. **Do not paste either plan's content** — they can open the indexes for the readiness lists and drill into the per-task / per-test files.
3. Name any **plan-review findings folder or revision-notes folder that exists** for this branch — `<state_dir>/task_plan_reviews/<branch>/`, `<state_dir>/business_parity_reviews/<branch>/`, `<state_dir>/architecture_reviews/<branch>/`, `<state_dir>/ui_test_plan_reviews/<branch>/`, `<state_dir>/plan_revisions/<branch>/` — as **uncommitted artifacts to include when they commit the plan**: no flow step on this path stages them, so a commit covering only the story index and the per-task files loses them at PR time. Check which of the five are present and list only those.
4. Tell them the next step: open the story index, review it (and any per-task / per-test files), and run `/devscene:branch-implement-plan-semi-autonomous` when ready — its QA phase will execute the UI-test plan during implementation.
5. Emit the mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it, its `none` form included. `<N>` is the count of the blocks you wrote at the core's `## Convergence` record step.

Then stop. Do not auto-proceed to implementation — the user must approve the plan first.

---

## What this fork does NOT redefine

Everything else is canonical in the core, and the heartbeat format, the caps and the phase gates in the planning graph the walker walks.
