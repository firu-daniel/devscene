# Skeptic Review: feat_driver_for_every_headless_run

## Context

**Branch:** `feat_driver_for_every_headless_run`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`: the configuration check and `config set`, `doctor`'s `flow-host` check, the watcher and run library templates, the schema, the test suites, and the documents. 36 run-artifact files excluded from the reviewed diff.
**De-duplicated against:** the code review (six findings, all fixed on the branch) and the architecture review (no findings). The parity phase is off.

There is one net-new finding, a Must Fix. The new warning tells an adopter to delete the removed setting without upgrading the scripts first. A watcher written by an earlier release still reads the key, so deleting it turns the driver off for that repository without a log line.

What was checked and held, by reading; no suite was run:

- **Reached.** `spawn_engine` calls `planning_driver_ready` at every launch and resume with no setting read, and `config set` calls `removedSettingWritten` before anything is planned. No reader of the setting is left under `cli/src` or `cli/templates`.
- **Citations.** The task prompt says what the code and the documents claim: the setting is removed, a leftover one with any value is tolerated, and the engine-session fallback stays.
- **Not ready.** Each cause keeps its log line. An unreadable configuration now gives its own reason.
- **Assumption.** The one in `task_5_plan.md` holds: `registry-writer.test.mjs` starts no pass and no session.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Tell the adopter to upgrade the scripts before deleting the removed setting _(layer: cli, general)_

---

## Must Fix

### 1. The removed-setting warning tells an adopter to delete a key their installed watcher may still read
→ [finding_1.md](feat_driver_for_every_headless_run_skeptic_review/finding_1.md)
