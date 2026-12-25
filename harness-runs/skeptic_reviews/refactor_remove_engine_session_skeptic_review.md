# Skeptic Review: refactor_remove_engine_session

## Context

**Branch:** `refactor_remove_engine_session`
**Date:** 2026-12-25
**Reviewed:** the whole branch diff against `origin/dev`: the watcher and its suites, the other shipped scripts and templates, the plugin's commands, forks, cores and flow documents, the flow host, the run report and the project's documentation. 39 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (7 findings) and architecture review (1 finding); the parity phase is off, so there is no parity review.

The watcher half holds. The run driver's only hand-off really is `next: done` (`devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` prints `NEXT_DONE` and nothing else), any other status-`0` answer returns `2` before a pair is archived, every `spawn_engine` caller matches the four-argument signature, and the session flags are asserted against literals. What is left is in the plugin's text for a flow typed in a terminal, mostly on a branch where the run driver already worked: a pause that such a flow cannot leave, answers to the driver's own parks that go to the plan writer, a missing line for the skipped interactive tests, and one sentence that still has the watcher launch a command. Findings 1 and 2 were partly there before this branch, but the task prompt asks for exactly that case to work. This review ran no suite and no live session; every finding was confirmed by reading.

The run report's changes are docstrings and one test name; they were read and found clean. The flow host's source changes are docstrings, comments and the two ledger templates; they were read and found clean too.

The one incidental planning lead, on the spelling "gate launcher", was checked: neither core names it any more. No task file records an assumption.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Say that the watcher starts the fix round, not the autonomous command _(layer: plugin)_
2. [x] **Finding 3** — Give the task fork its line for the skipped interactive tests _(layer: plugin)_
3. [x] **Finding 1** — Have the user, not the watcher, remove `PAUSE` in a flow typed in a terminal _(layer: plugin, general)_
4. [ ] **Finding 2** — Keep the answers to the run driver's own parks away from the plan writer _(layer: plugin)_

---

## Must Fix

### 1. A flow typed in a terminal can never leave an operator pause, because the pause module still gives the cleanup to the watcher
→ [finding_1.md](refactor_remove_engine_session_skeptic_review/finding_1.md)

### 2. A task flow typed in a terminal hands the answers to the run driver's own parks to the plan writer
→ [finding_2.md](refactor_remove_engine_session_skeptic_review/finding_2.md)

---

## Should Fix

### 3. The core sends the skipped-QA line of the Done summary to a wording the task fork does not have
→ [finding_3.md](refactor_remove_engine_session_skeptic_review/finding_3.md)

### 4. The review-drop command still says the watcher launches the autonomous fix command
→ [finding_4.md](refactor_remove_engine_session_skeptic_review/finding_4.md)
