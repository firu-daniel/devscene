# Code Review: refactor_remove_engine_session

## Context

**Branch:** `refactor_remove_engine_session`
**Date:** 2026-12-25
**Reviewed:** the whole branch diff against `origin/dev` — the watcher and its suites, the other shipped scripts, the plugin's autonomous commands, forks, cores and flow documents, the flow host, the run report, and the project's documentation. 29 run-artifact files excluded from the reviewed diff.

The behaviour the task prompt asks for is in place. `planning_driver_run` accepts only `consumed:` then `next: done` on every engine, any other status-`0` answer is a failed drive that archives nothing on the driver's word, and no launch path or prompt for a session of the watcher's own is left. Every `spawn_engine` caller matches the new four-argument signature, and only `launch_run` and a job started with resume `none` pass `fresh`. The flags and the environment the driver receives are asserted against literals. The findings are all text: descriptions outside the plan's register that the removal made false or left behind, and wording in the suites.

**Tests:** this review ran no suite; every conclusion here rests on reading the diff and the tree. **The sweep:** `review-sweep.sh` exited 0 with no hits, so none became a finding, and the diff adds no exported symbol. **Parity:** the phase is off. **Planning lead:** the incidental finding on the spelling "gate launcher" was checked; `plugin/instructions` no longer carries it. No task file records an assumption. There were no per-unit reviews to reconcile.

- `devscene-run-report`: import boundary, module docstrings, no change to a rendered form or to the command's output — clean.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 7** — Name the watcher's own session, not an engine session, in the run driver suite, and fix one spacing slip _(layer: cli)_
2. [x] **Finding 1** — Correct the docs command's sentence on what the prompt-injection screen parks on _(layer: plugin)_
3. [ ] **Finding 2** — Correct who issues the gate launcher in the generated permission profile's notes _(layer: cli, general)_
4. [ ] **Finding 3** — Say when the watcher runs the run-analytics script in the two script READMEs _(layer: cli)_
5. [ ] **Finding 4** — Say that a dropped filename picks an engine, not an engine command _(layer: cli, general)_
6. [ ] **Finding 5** — Correct who parks on a launcher refusal in the sandbox record _(layer: general)_
7. [ ] **Finding 6** — Stop attributing question files to a terminal session in the flow host and the watcher document _(layer: devscene-flow-host, general)_

---

## Should Fix

### 1. The docs command says the screen parks on a fail-closed halt, which step 0 no longer does
→ [finding_1.md](refactor_remove_engine_session_code_review/finding_1.md)

### 2. The generated permission profile still says the orchestrating session runs the gate launcher
→ [finding_2.md](refactor_remove_engine_session_code_review/finding_2.md)

### 3. Two READMEs say the watcher records analytics after every headless session
→ [finding_3.md](refactor_remove_engine_session_code_review/finding_3.md)

### 4. Two READMEs say a dropped filename picks the engine command
→ [finding_4.md](refactor_remove_engine_session_code_review/finding_4.md)

### 5. The sandbox record cites G.1 for a launcher refusal that G.1 no longer handles
→ [finding_5.md](refactor_remove_engine_session_code_review/finding_5.md)

### 6. The flow host and the watcher document attribute parks to a terminal session, which writes none
→ [finding_6.md](refactor_remove_engine_session_code_review/finding_6.md)

---

## Nice to Have

### 7. The run driver suite still speaks of an engine session
→ [finding_7.md](refactor_remove_engine_session_code_review/finding_7.md)
