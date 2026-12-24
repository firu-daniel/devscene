# Skeptic Review: fix_driver_unpushed_commits

## Context

**Branch:** `fix_driver_unpushed_commits`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`, 95 files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 33 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (1 finding), all four fixed on the branch; the reference-parity phase is off.

One net-new finding: a task run stopped by STOP, the kill switch or PAUSE over a finished ledger resumes into an agent session, not the run driver, when the operator pushed the held commits from the main checkout first. A probe confirmed it for STOP and PAUSE.

Checked and clean: every new function has a caller on the path that needs it. Every commit of the flow host that pushes goes through `commit_artifact`, so it carries the hold flag, and no such commit can itself add a workflow file: the screen's input paths all lie under the state directory, and the end-of-run step puts workflow files back. `HARNESS_JOB_MODE` reaches the driver in a job, since `session_env` removes only the profile's credential names and the two in `SESSION_ENV_STRIP_EXTRA`. The planning round's one incidental lead, the docs fake commit wrapper, is settled by `devscene-flow-host/tests/held_push_remote.py`. No plan file records an assumption. These were confirmed by reading.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Relaunch the run driver after its own clean stop, whatever the push state is by then _(layer: cli, general)_

---

## Should Fix

### 1. After STOP or PAUSE at a held push over a finished ledger, a hand push from the main checkout makes the resume start an agent session
→ [finding_1.md](fix_driver_unpushed_commits_skeptic_review/finding_1.md)
