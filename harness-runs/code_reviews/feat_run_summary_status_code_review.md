# Code Review: feat_run_summary_status

## Context

**Branch:** `feat_run_summary_status`
**Date:** 2026-12-17
**Reviewed:** the whole branch diff against `origin/dev` (`git diff origin/dev...HEAD`), 8 files: the `completed` notification's run-summary clause in `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit` with its new suite `cli/test/watcher-completed-summary.test.mjs` (Task 1); the `completed` comment's outcome line and `Run summary:` link in `cli/templates/scripts/remote-run.sh` → `verb_deliver` / `deliver_comment` with new cases in `cli/test/remote-deliver.test.mjs` (Task 2); the **Run summary** sub-bullet of step 4 in `plugin/commands/branch-status.md` (Task 3); and the matching passages in `docs/watcher.md`, `docs/remote-execution.md` and `docs/github-run-control.md` (Task 4). Two-pass mode: `harness-runs/task_plan_point_reviews/feat_run_summary_status_task_plan/` does not exist, so Pass 2 had no per-unit candidates. 11 run-artifact files excluded from the reviewed diff.

Every behavioural change has its required test. Task 1's suite covers a committed summary, no summary, a written but uncommitted summary, a `user_review` launch, a `docs` launch, and the clause joined after the headless interactive-test detail. Task 2's cases cover the outcome line and link on the pull-request comment and the issue comment, the issue-only comment when no pull request opens, a summary with no outcome line, no summary on origin (with the one line that says so), and a round's comments left unchanged. This review ran no suite; whether the tests pass is for the Run gates phase to establish. The Pass 0 sweep (`review-sweep.sh`) exited 0: no hits, so no findings from it. The sweep document was read from `origin/dev`, because this run copy has no local `dev` branch. The new-exported-symbol caller check found nothing to check: the diff adds no exported symbol under any layer path, only shell code inside existing functions and test files. Parity is off (`phases.parity` is `false`). There are no `**Assumption:**` lines under `harness-runs/task_plans/feat_run_summary_status/`, and no `## Incidental findings (not gating)` entries in the planning rounds that exist.

Checks run across segments, all clean:
- All three readers build the same path, `<state_dir>/run_summaries/<branch>.md`. It matches the producer's `run_summary_path` (`devscene-flow-host/src/devscene_flow_host/records/run_reports.py`, `RUN_SUMMARY_DIRECTORY`) and the commit point's `--artifact run-summary` path (`cli/templates/scripts/lib/unit-commit-lib.sh`).
- The parsing in `deliver` and in `branch-status` uses the same strings the summary template writes (`render/summary_templates/task_run.md`): `## Task run`, `**Outcome:** `, `### Owed before branch merge`, `### Owed after branch merge`.
- Every string the docs quote is a string the scripts or the command actually produce: `run summary on the branch: `, `Run summary: `, and `Run summary: none on <source> yet — a task run writes it when it completes`.
- Job mode still hands the detail to the push notifier, and only `job_report` withholds it, so `docs/remote-execution.md` → `### The interactive-test phase` remains accurate.

- **cli** — clean against `.claude/context/cli.md` and `.claude/context/conventions.md`:
  - Both scripts only read the summary and never write or commit it.
  - The state directory comes from `run_state_dir` / `hr_state_dir`, never a literal.
  - Neither script adds a `git add -A`, and no `.sh` table or registry name is retyped.
  - The new test file opens with its rule, builds its fixtures under the temp directory, and spells every expected string literally.
  - The new test is behavioural, not tree-reading, so it owes no `treeGuards` entry.
- **plugin** — clean against `.claude/context/plugin.md`:
  - The new sub-bullet cites by `${CLAUDE_PLUGIN_ROOT}` path.
  - It reads the file under `untrusted_input.md` → `## The rule`, and `branch-status.md` is already on that file's roster.
  - It contains no adopter literal, no line coordinate, and no text that changes nothing the command does.
  - It reads the file once, from step 3's artifact source.
- **general** — clean against `.claude/context/conventions.md`: the three docs pages change only the passages in the story's scope register marked `change`, and every new sentence matches what the code does.
- **Lessons ledger** — all `harness-runs/lessons.md` entries checked; none applies to a defect in this diff.

## Phase 2 Readiness — Ordered Fix List

No findings.
