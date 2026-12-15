# Skeptic Review: feat_run_summary_file

## Context

**Branch:** `feat_run_summary_file`
**Date:** 2026-12-15
**Reviewed:** the whole-branch diff against `origin/dev`: 79 files across `cli`, `plugin`, `devscene-flow-host` and `general`. 42 run-artifact files excluded from the reviewed diff. This review was de-duplicated against the committed code review (`harness-runs/code_reviews/feat_run_summary_file_code_review.md`, Findings 1–5) and the committed architecture review (`harness-runs/architecture_branch_reviews/feat_run_summary_file_arch_review.md`, Findings 1–4). No parity review exists, because `phases.parity` is `false`, so check 2's parity leg did not apply. Check 2's runtime-address leg found nothing to compose: no host, region or URL is assembled.

**What was verified first-hand.**

- **Check 1, wiring.**
  - `RunReportsTarget` reaches every row's `NodeSessions`: setup, planning, loop, Run gates and single rows.
  - `commit_run_reports` runs in `commands/run_driver.py` → `_drive`'s `finally`, after `Observations.finish`.
  - `run-summary.sh` hands off to `devscene-run-summary`, which is declared in `[project.scripts]` and registered in `OUTER_LOOP_SCRIPTS` as agent-invocable.
  - The `run-reports` and `run-summary` kinds exist in `ucl_artifact`, and the record is excluded from `ucl_stage_set`.
  - Override L, Override 7 and the core's B.1/C2.1 bullets each call the module or the wrapper they name.
- **Check 3, citations.**
  - The `; gate runs not collected: …` clause and its `none observed` form exist in the core's `### D.2 Done summary`.
  - `run_reports.md` is on the rosters of `main_repo_resolution.md` and `agent_return_contract.md`, and its own roster names its three citers.
  - Every `**Assumption:**` line of `task_plans/feat_run_summary_file/` was judged against the diff. Task 5's routing-outcome assumption is already superseded by code review Finding 1. No other assumption settles a high-stakes or irreversible choice.
- **Check 5, runtime.** A read-only render probe ran `read_task_run_phases`, `read_task_run_review`, `read_run_reports` and `render_task_run_section` against this branch's own records, without `append_task_run_section`. It was run as `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_render_probe.py <repo_root> feat_run_summary_file`. It printed a whole section:
  - every open ledger entry named on the Outcome line;
  - `not enabled` for parity, QA and docs, read off the recorded `phases:` line;
  - `converged on attempt 2` for the branch review (`review_0.md` holds Must Fix, `review_1.md` does not);
  - every per-task assumption under its task;
  - Code review Finding 5 as dispositioned;
  - `plan writer: not reported`, since no record exists yet.

The one net-new finding is a Prose volume addition to the autonomous fork.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Drop the rationale clause from commit-point entry 20 of the autonomous task fork _(layer: plugin)_

## Must Fix

### 1. Commit-point entry 20 gains a rationale clause its reader does not act on
→ [finding_1.md](feat_run_summary_file_skeptic_review/finding_1.md)
