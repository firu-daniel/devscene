# Code Review: feat_run_summary_file

## Context

**Branch:** `feat_run_summary_file`
**Date:** 2026-12-15
**Reviewed:** the whole branch diff against `origin/dev`: 79 files, 5049 insertions, 203 deletions. It covers:

- **cli:** the commit wrapper's `run-reports` / `run-summary` artifact kinds and the unit-stage exclusion (Task 1), the reviewers' wording check (Task 3), the shipped `run-summary.sh` with its `OUTER_LOOP_SCRIPTS` row and state-dir README (Task 10).
- **plugin:** the reviewers' `corpus_staleness` field and schemas (Task 2), the `run_reports.md` module, the core's and forks' recording steps, and Override L (Tasks 11–13).
- **devscene-flow-host:** the run reports record, its driver wiring, the phase and review readers, the renderer and its packaged template, and the `devscene-run-summary` command (Tasks 4–9).
- **general:** the self-adopted script copies (Task 14) and the developer documentation (Task 15).

34 run-artifact files excluded from the reviewed diff.

**Tests.** Every new module ships with its suite: six new flow-host test files, each opening with its rule docstring, and the cli suites for the wrapper, the stage set, `init` and the wording check. Whether they pass is the Run gates phase's to establish. This review ran no suite. The only new tree-reading assertion lives in `cli/test/agent-return-schemas.test.mjs`, which is already registered in `treeGuards`.

**Pass 0.** The grep sweep (`review-sweep.sh`, rows read from `origin/dev`'s `.claude/review-sweep.md`) exited 0 with no hits, so 0 findings came from it. The new-exported-symbol caller check found every new entry point wired: `record_report` from `host/node_sessions.py` and `commands/run_summary.py`, `commit_run_reports` from `commands/run_driver.py`, the readers and renderer from the command, and `main` from `[project.scripts]`.

**Parity.** Off (`phases.parity` is `false`).

**Pass 2.** Two-pass mode was requested, but `harness-runs/task_plan_point_reviews/feat_run_summary_file_task_plan/` does not exist, so there were no per-unit findings to reconcile.

**Corpus staleness, noted here because this review's return has no field for it.** `.claude/context/conventions.md` → `## Commit-message policy`'s fixed-form subject list does not carry the two subjects this branch adds to `ucl_artifact`: `chore: Record run reports for <branch>` and `chore: Add run summary for <branch>`. That restatement is owed by a supervised `/devscene:analyze` re-run or a hand edit, not by an implementer.

Every layer the diff touched (cli, plugin, devscene-flow-host, general) carries a finding. `docs-retrieval-service/` and `graphscene/` were not touched.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Drop the rationale clause from the reviewers' `corpus_staleness` rule paragraph _(layer: plugin)_
2. [ ] **Finding 2** — Hold the reviewers' `corpus_staleness` rule line equal with a static check _(layer: cli)_
3. [ ] **Finding 4** — Correct the headless-QA bullet in `docs/remote-execution.md` _(layer: general)_
4. [ ] **Finding 5** — Re-render the example's `settings.autonomous.json` _(layer: general)_
5. [ ] **Finding 1** — Record a reviewer's report from its own `outcome`, so a return re-routed as `questions` still reaches the record _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The run driver drops a reviewer's `corpus_staleness` whenever the same return also carries questions
→ [finding_1.md](feat_run_summary_file_code_review/finding_1.md)

### 2. The reviewers' shared `corpus_staleness` rule paragraph is stated in two agent definitions with no static check holding them equal
→ [finding_2.md](feat_run_summary_file_code_review/finding_2.md)

### 3. Both reviewer definitions gain a rationale clause their reader does not act on
→ [finding_3.md](feat_run_summary_file_code_review/finding_3.md)

---

## Should Fix

### 4. `docs/remote-execution.md` still gives a task run's headless-QA line in the old form, and names the wrong owner for the new wording
→ [finding_4.md](feat_run_summary_file_code_review/finding_4.md)

### 5. `examples/notes-app/.claude/settings.autonomous.json` was not re-rendered after this branch changed its template and the agent-invocable script set
→ [finding_5.md](feat_run_summary_file_code_review/finding_5.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

No call-outs: `phases.parity` is `false`, so there is no reference implementation to diverge from.
