# Code Review: feat_driver_for_every_headless_run

## Context

**Branch:** `feat_driver_for_every_headless_run`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`: the setting's removal from the schema, the model, the run library and this repository's configuration; the tolerated leftover setting and the `config set` refusal; `doctor`'s `flow-host` severity; the watcher's launch; the test suites; and the documents and templates. 28 run-artifact files excluded from the reviewed diff.

The code does what the task prompt asks, and there is no Must Fix. The six findings are documents, comments and help text that still describe the old launch or miss a new rule.

- **Behaviour.** Every launch and resume asks `planning_driver_ready`, with no setting read. A launch that is not ready keeps its log line and its engine session. A leftover setting of any type is a warning, every other unknown key stays an error, and `config set` refuses to write the setting by its own key, by a path beneath it or inside an object.
- **Tests.** This review ran one suite, `cli/test/removed-setting.test.mjs`: 11 passed, 0 failed. The other changed suites were read, not run.
- **Sweep.** `review-sweep.sh` exited 0 with no hit. The sweep document was read at `origin/dev`, because this run copy has no local `dev`.
- **New exports.** `removedSettingWritten` is called from `cli/src/commands/config.ts`; `RemovedSetting` is its return type.
- **Per-unit reviews.** The per-unit findings folder does not exist for this branch, so nothing was carried over. The planning rounds hold no incidental findings.
- **Assumptions.** One is recorded, in `task_5_plan.md`: `cli/test/registry-writer.test.mjs` is left unedited because it starts no pass and no session. It holds: the suite only sources the watcher's `status` and calls `registry_set` and `classify_run_exit`.

Layers touched with no finding:

- **plugin:** the added text in `plugin/docs/AUTONOMOUS_FLOW.md` came back clean on citation form, placeholder spelling and adopter-specific literals.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 6** — Drop the removed setting from the headless QA suite's header _(layer: cli)_
2. [x] **Finding 5** — Name the removed-setting refusal in the config help text _(layer: cli)_
3. [x] **Finding 3** — Correct the executor docstring's pilot wording and citation _(layer: devscene-flow-host)_
4. [x] **Finding 4** — State the built driver environment as a gate 5 precondition _(layer: general)_
5. [x] **Finding 2** — Record that the pilot ended in the flow-graph document _(layer: general)_
6. [ ] **Finding 1** — Describe a headless run as the driver's in three documents _(layer: general)_

---

## Should Fix

### 1. Three documents still describe a headless run as one engine session
→ [finding_1.md](feat_driver_for_every_headless_run_code_review/finding_1.md)

### 2. The flow-graph document still says a cost comparison will judge the pilot
→ [finding_2.md](feat_driver_for_every_headless_run_code_review/finding_2.md)

### 3. The executor's docstring still names the pilot and a retired script
→ [finding_3.md](feat_driver_for_every_headless_run_code_review/finding_3.md)

### 4. Gate 5 does not say that `doctor` now needs a built driver environment
→ [finding_4.md](feat_driver_for_every_headless_run_code_review/finding_4.md)

---

## Nice to Have

### 5. `config --help` does not mention the refusal of a removed setting
→ [finding_5.md](feat_driver_for_every_headless_run_code_review/finding_5.md)

### 6. A watcher suite's header still ties a driver flag to the removed setting
→ [finding_6.md](feat_driver_for_every_headless_run_code_review/finding_6.md)
