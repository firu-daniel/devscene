### Task 8 — Raise the held push at a row's start and at each commit that pushes

**Goal:** a row that meets a held push at its start, or at a commit carrying its own push, ends there by raising `HeldPushError`, with its commit landed and its saved walk at the call that made it.

**Depends on:** Task 7, whose `run_engine` catches `HeldPushError(paths=())` from any row and parks, pauses or halts. Task 6 defines the error in `host/push_points.py`; it is not a `CommitPointError`, so the steps' `except (CommitPointError, RecordError)` clauses let it through. Task 5 makes `commit_artifact(…, push=True)` return `pushed == "held"` when the commit landed, or nothing was left to commit, and the push was held.

**Why raising is safe.** The run stops as a kill between a commit and its recorded outcome would: the row's saved step stays the call, and the next drive runs that call again, finds the commit landed and goes on. GraphScene lets a function's exception through, as it does `PushPointError` today.

**What does not raise.** The flows' `push_branch` nodes keep their own `push_held` park. The commits a drive makes after a row has stopped, `Observations.finish`, `commit_run_reports` and the partial-round commits, ignore a held push: Task 7's checks and Task 9's find it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/drive_start.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`
- `devscene-flow-host/tests/test_drive_start.py`, `devscene-flow-host/tests/test_entry_ticks.py`, `devscene-flow-host/tests/test_screen_functions.py`, `devscene-flow-host/tests/test_docs_document_commits.py`, `devscene-flow-host/tests/test_planning_run.py`

**Work:**

- [ ] `drive_start.py` → `publish_landed`: `held` still narrates `publish: push held — <paths>`, then raises `HeldPushError(held_paths)`, so `prepare_drive` runs no restore and the walk is not entered.
- [ ] `entry_ticks.py` → `report_push`: for `held`, narrate `PUSH_LINE` as for any value that is not `yes`, then raise `HeldPushError()`, but only when `landed_wrong_reason(result, flip=None)` is `None`, so a commit that landed wrong still parks as such. This covers the ledger ticks, the docs survey, statistics, observations, digest, run-summary and UI-test plan steps, and the docs catalog entries and run summary section, which all call it after their outcome is settled and outside their own `except` clauses.
- [ ] `screen_functions.py` → `_commit_rescreened`: raise `HeldPushError()` when the result's `pushed` is `held` and it did not land wrong.
- [ ] `docs_document_commits.py`: `close` and `finish` commit the target list inside code that must still end. `close` keeps the error until it has narrated the skipped target, added its observation and cleared the progress record, then raises it. `finish`'s `except Exception` must not swallow it. `save` needs nothing: its re-run finds the target ticked at `HEAD`.
- [ ] Tests. A held publish raises with its paths and runs no restore, with and without `keep_walk`, replacing `test_a_held_push_continues_to_the_restore` and the held row of the publish table. `report_push` raises for `held`, not for `failed`, `refused` or `gone`, and not for a commit that landed wrong. The re-screened commit raises. `close` clears its record before raising, and `finish` raises. In `test_planning_run.py`, the unanswered park whose push is still held now raises from the second `run_planning`, still with no node run and no second question.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_drive_start.py`, and the same for each other test file in `### Targets`, pass.
- `git grep -n "except Exception" -- devscene-flow-host/src/devscene_flow_host/host` shows no clause that encloses a `report_push`, `tick_entry` or `publish_landed` call without letting `HeldPushError` through.
- The docstring of each changed module states the new raise.

**Deviations from plan:**

- The raise condition lives in one shared function, `entry_ticks.py` → `raise_held_push`, which `report_push` and `screen_functions.py` → `_commit_rescreened` both call, instead of being written twice.
- The docstrings of `report_push`'s callers outside `### Targets` said a push that did not land changes no outcome, or that each method answers only `Completed`. Both are now false for a held push, so `run_complete_step.py`, `statistics_step.py`, `docs_survey_step.py`, `observations_step.py`, `clarification_digest_step.py`, `ui_test_plan_step.py`, `catalog_commits.py` and `catalog_summary.py` name the raise. No code in them changed.
