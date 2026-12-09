# Code Review: feat_headless_qa_skip

## Context

**Branch:** `feat_headless_qa_skip`
**Date:** 2026-12-09
**Reviewed:** the whole branch diff against `origin/dev`, 20 files, segmented by layer:
- the watcher's `headless_qa_skipped`, which replaces `job_qa_remote_skipped`, with its prompt clause, driver flag and `completed` notification (Task 1);
- the new `cli/test/watcher-headless-qa-skip.test.mjs`, the edits to the planning-driver and remote-job suites, the `flow_progress` README template and the `phases.qa` model comment (Task 2);
- the §1.3 / §1.4 ledger contract and both planning forks (Task 3);
- Override K in both orchestration forks and `plugin/docs/AUTONOMOUS_FLOW.md` (Task 4);
- the flow host's ledger template and its expected literal (Task 5);
- the schema description, `docs/config.md`, `README.md`, `docs/remote-execution.md` and `docs/watcher.md` (Task 6);
- `docs/flow-graph-walker.md`'s driver bullet, its change note and the #562 real-run record (Task 7).

12 run-artifact files excluded from the reviewed diff.

**Headline.**
- **Core change.** The predicate drops only the job-mode test. All three call sites moved to it, and no caller of `job_qa_remote_skipped` or `remote_qa_clause` remains under `cli/templates`. The self-adopted `scripts/autonomous-watcher.sh` still carries them by design, since it is `init` output re-rendered after merge.
- **Ledger template.** The flow host's `host/ledger_templates/task.md` line and the §1.3 task template line were changed identically.
- **Tests.** The required accompanying test is present: the new suite covers the local half (`task` and `user_review` skipped, `docs` untouched, `phases.qa` `false` untouched). The local planning-driver case now asserts `--remote-skipped qa` and a `[-]` `E`. Whether these pass is Phase G's to establish: this review ran no suite.
- **Real-run record.** It matches the task prompt's `## Decided` entry. The cited `harness-runs/code_reviews/feat_skeptic_review_driver_code_review.md` exists.
- **Pass 0 sweep.** `review-sweep.sh` exited `0` with no hits, so 0 candidates and 0 findings. The sweep rows were read from `origin/dev`, because this run copy has no local `dev`.
- **Pass 0 caller check.** The diff adds no new exported symbol, so there was nothing to check.
- **Planning leads and assumptions.** The planning rounds' `## Incidental findings (not gating)` sections yielded no leads, and no `**Assumption:** ` line is recorded under `harness-runs/task_plans/feat_headless_qa_skip/`.
- **Pass 2.** The supplied `per_task_findings_root` (`harness-runs/task_plan_point_reviews/feat_headless_qa_skip_task_plan/`) does not exist, so Pass 2 had nothing to reconcile.
- **Parity.** `phases.parity` is `false`, so no parity review applies.

Three findings remain, none of them Must Fix: wording the scope register's greps did not reach, and one inline adopter command.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Name the terminal route, not "locally", in the remote `completed` comment and `doctor`'s remote-execution warning _(layer: cli)_
2. [x] **Finding 1** — Key the three remaining Override K routing sentences on `remote-skipped: qa`, not "the remote-job skip" _(layer: plugin)_
3. [x] **Finding 2** — Put `/devscene:branch-qa-test <branch>` in a fenced block in `docs/remote-execution.md` → **The terminal route.** _(layer: general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. Three "does NOT redefine" / Phase D sentences in the autonomous forks still key Override K on "the remote-job skip"
→ [finding_1.md](feat_headless_qa_skip_code_review/finding_1.md)

### 2. `docs/remote-execution.md` → **The terminal route.** hands the adopter `/devscene:branch-qa-test <branch>` inline, in a line this branch rewrote
→ [finding_2.md](feat_headless_qa_skip_code_review/finding_2.md)

---

## Nice to Have

### 3. The remote `completed` comment and `doctor`'s remote-execution warning still send the operator to run `branch-qa-test` "locally"
→ [finding_3.md](feat_headless_qa_skip_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section is empty.
