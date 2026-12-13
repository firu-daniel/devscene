# Skeptic Review: fix_run_analytics_driver_time

## Context

**Branch:** `fix_run_analytics_driver_time`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev`, 16 files: the watcher's work-interval recording, `run-analytics.sh` and its two `jq` programs, two state-directory READMEs, eight test suites, `docs/watcher.md` and `plugin/commands/branch-status.md`. 20 run-artifact files excluded from the reviewed diff.

**De-duplicated against** the code review (one finding, the watcher document's output table) and the architecture review (one finding, the fixed names `branch-status` reads). The parity phase is off, so no parity review exists. The planning rounds hold no incidental findings.

**Conclusion.** No Must Fix. The new code is wired: `record_work_event` is called at the start and stop of the launch subshell and at both teardown sites, `run-analytics.sh` calls the new mode, and both report modes use the same roll-up. Every driver run (setup, planning, unit loops, Run gates) records its sessions through `NodeSessions`, so its agents reach the slowest sub-agent choice. Both recorded assumptions (Tasks 1 and 6) match the code. Two Should Fix findings remain, both about what a reader is shown: the report's Wall can now exceed its Span with no explanation, and the digest has no rule for a record that holds no session.

**What was executed.** Two probes ran the branch's `jq` programs over built documents through `bash scripts/scratch-run.sh`; each finding states what its probe showed. No test suite was run, so whether the tests pass is for the Run gates phase to establish. The watcher's shell paths were confirmed by reading only.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Say how the digest prints a time figure that is null _(layer: plugin)_
2. [x] **Finding 1** — Explain in the report why Wall can exceed Span _(layer: cli)_

---

## Should Fix

### 1. Explain in the report why Wall can exceed Span
→ [finding_1.md](fix_run_analytics_driver_time_skeptic_review/finding_1.md)

### 2. Say how the digest prints a time figure that is null
→ [finding_2.md](fix_run_analytics_driver_time_skeptic_review/finding_2.md)
