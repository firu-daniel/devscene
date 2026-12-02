# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_1_plan.md` — the new `ledger_flipped:` line and the `gone` split break `cli/test/commit-on-branch-unit.test.mjs`, which the task neither targets nor edits**
   Task 1 prints `ledger_flipped:` on every front-end call, as `none` when `--flip` is absent. It also moves push-branch.sh's `no longer has` line from `pushed: failed` to `pushed: gone`. `cli/test/commit-on-branch-unit.test.mjs` asserts the front-end return block byte for byte. Its case `'task with a work file: ticked, staged, worded and returned'` uses `assert.equal(result.stdout, [... 'plan_flipped: 1. [x] **Task 1** — …', 'pushed: no', ''].join('\n'))`, so after Task 1 that stdout carries a `ledger_flipped: none` line the literal does not have. The same suite's `PUSH_FAILURE_LINES` table, and the doc comment above it, pairs `'push-branch.sh: $remote no longer has $branch'` with the `fe_push` pattern "that reports it as `pushed: failed`". That pairing is what Task 1 changes. Task 1's `### Targets` names only its two new suites. Under the test-run rule the unit never runs this suite (it neither creates nor edits it, and it is no tree guard), so the break first surfaces at the Run gates phase.
   **Raised against:** "Print `ledger_flipped:` after `plan_flipped:`, as the ticked ledger line, `already-[x]: <line> — not flipped by this call`, or `none` when `--flip` was not given."
   **Must hold:** Every existing `cli/test/` suite that asserts the front-end return block's exact lines, or the `fe_push` classification of a push-branch.sh line, is a target of the task that changes that block or classification, and is updated to the new contract in the same task.
   **Class:** Wrong build
   **Failure:** If the Task 1 implementer follows its Targets and Work as written, then `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` fails `'task with a work file: ticked, staged, worded and returned'` on the extra `ledger_flipped: none` line, a test Task 1 never edited.
   **Fix:** In `task_1_plan.md`, add `cli/test/commit-on-branch-unit.test.mjs` to `### Targets`. Add a Work sub-bullet that inserts `ledger_flipped: none` into the exact-stdout literal of `'task with a work file: …'`. In the same sub-bullet, move the `no longer has` pair out of `PUSH_FAILURE_LINES`, or relabel it, so the table and its comment state `pushed: gone`. Name that suite in `**Verification:**` as a file the task edits.

2. **`task_13_plan.md` — two flow-host suites that drive planning end to end are broken by Tasks 9–11 and owned by no task**
   `devscene-flow-host/tests/test_planning_driver_control.py` and `devscene-flow-host/tests/test_planning_driver_command.py` both run `devscene_flow_host.commands.planning_driver.main` end to end over `cli/templates/scripts/flows`.
   - Their fake wrappers print no return block. `test_planning_driver_control.py` → `_plant_wrapper` only logs its argv and runs `exit 0`, and `test_planning_driver_command.py` plants `"#!/usr/bin/env bash\nexit 0\n"`.
   - Neither plants a `push-branch.sh` or a `restore-run-copy.sh` under its `bin` scripts directory.
   - After Task 11, every drive runs `prepare_drive` after `open_walker` and before `decide_planning_entry`. A missing restore script then exits non-zero, which Task 10 raises as `RestoreError`, a fault. That breaks even `test_a_fully_resolved_ledger_hands_off_consuming_nothing` and `test_the_module_runs_as_a_program_writing_to_the_real_stdout`.
   - Every commit in `test_planning_driver_control.py` also becomes a `landed_wrong` park, because `landed_wrong_reason` finds no `commit_sha:` and no `files_committed:`.

   Task 13's `### Targets` lists ten suites and the support modules, but not these two. Its fake-script and full-return-block Work bullet is scoped to "the fake main checkout these suites drive planning in", meaning the listed ones. This also repeats the ledger lesson *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer (a probe's setup, a fixture helper) write the field too."* (`harness-runs/lessons.md` → `## Evidence and measurement`).
   **Raised against:** "`devscene-flow-host/tests/test_planning_run.py`, `devscene-flow-host/tests/test_planning_driver_walk.py`"
   **Must hold:** Every existing flow-host suite that runs a planning drive through `run_planning` or `planning_driver.main` is a target of a task that plants the fake `push-branch.sh` and `restore-run-copy.sh` its drive now calls. Each such suite's fake commit wrapper prints Task 1's full return block.
   **Class:** Wrong build
   **Failure:** If the Task 13 implementer edits only the suites its Targets list, then `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_driver_command.py` fails `test_a_fully_resolved_ledger_hands_off_consuming_nothing` with a fault exit instead of `(0, "consumed:\n", "")`. `tests/test_planning_driver_control.py`'s drives park as `landed_wrong` at their first commit node.
   **Fix:** In `task_13_plan.md`, add `devscene-flow-host/tests/test_planning_driver_control.py` and `devscene-flow-host/tests/test_planning_driver_command.py` to `### Targets`. Extend the fake-script Work bullet to their own `_plant_wrapper` / `_plant_repo` helpers: plant executable `push-branch.sh` and `restore-run-copy.sh` that print `pushed` and `restored: none`, and make the fake commit wrapper print the full return block. Update any wrapper-call log expectations they hold to the new `--flip` calls. Name both files in `**Verification:**`.

## Should Fix
1. **Scope register (`feat_commit_push_tick_story_plan.md` → `## Scope register`) — disposition (ii): no derivation entry reaches these sites, which this branch makes stale.**
   - `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md` say "The commit call prints 5 lines (incl. `pushed:`), plus one for each of `staged: index-only` and `index_sync: failed` it adds." After Task 1 a front-end call prints `ledger_flipped:` as well, so the count is six.
   - `docs/remote-execution.md` → `## 11. Security` says "Workflow edits are supervised-only, in every unattended run … `push-branch.sh` refuses the first push … and the watcher fails the run at once". The planning driver's push node now holds through `--hold-workflows` and parks instead.
   - `.claude/context/graphscene.md` says "`static_violations` returns … otherwise checks 1, 2, 3, 8 and 9 in that order". Task 8 adds check 13. This is a conventions document, so it takes a `no-change` row with a `stale-rule` entry in `corpus_staleness`.
   - `docs/github-issue-trigger.md` (its workflow-edit bullet) is reached by the same probe and needs a disposition.

   A corrected derivation entry, strictly wider than C1–C5, adds a sixth command: `git grep -lE 'prints 5 lines|commits to send|checks 1, 2, 3, 8 and 9|supervised-only' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`. Each file it lists becomes a row. Research and review records such as `docs/work-report-research/reviews/user-review-fix-plan-writer.md` take `no-change`.
2. **`task_12_plan.md` — the existing check-11 and check-12 planted cases in `devscene-flow-host/tests/test_core_agreement.py` mutate `graph["nodes"]["flip_p3"]`, which Task 4 removes.** Task 12 edits that file and must pass it, but its Work names only the new check-14 cases and the real-graph case. Add a sub-bullet that re-points those cases at a surviving function node (for example `commit_task_plan`), with their expected texts rewritten as literals.

## Nice to Have
1. **Story index `## Context` → "Out of scope"** cites the owed real-run checks to "README §12 item 9". The task prompt places them at README §10 item 9.
