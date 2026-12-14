### Task 17 — Add `host/observations_step.py`: write, commit and tick

**Goal:** Give the observations graph its three functions, so the step always ends with its entry ticked and never stops the run over an observation it could not write.

**Depends on:**

- Task 1, the graph's functions and outcomes: `write_closing_observations` → `written`; `commit_observations` → `committed` or `not_committed`; `tick_observations` → `committed` or `landed_wrong`.
- Task 8, `Observations.add_once(category, problem, evidence, cost) -> bool` and `async commit(flip) -> CommitResult`, which raises `CommitPointError` on a refusal.
- Task 13, `records/ledger.py` → `OBSERVATIONS_ENTRY`, which `flip_ledger_entry` accepts.
- Task 16, `closing_entries(repo_root, state_dir, branch, log) -> tuple[ClosingEntry, ...]`.

**What is shared.** `host/statistics_step.py` → `StatisticsFunctions` already ticks an entry alone, logs a landed commit and reports a push that did not land. Both steps must use one copy of that code.

**Where this task stops.** The walk and its park are Task 19's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py`
- `devscene-flow-host/tests/test_observations_step.py` (new)

**Work:**

- [ ] **The shared code.** `host/entry_ticks.py` takes `_tick`, `_landed` and `_report_push` from `StatisticsFunctions` as functions over the entry, the narrator and the observations. `StatisticsFunctions` calls them. Its log lines and observations keep their text, so `tests/test_statistics_step.py` is not edited.
- [ ] **`write_closing_observations`.** It adds each of `closing_entries`' items with `add_once` and answers `Completed("written")`. Any `Exception` is one `D: closing observations not written: <cause>` log line and the same answer.
- [ ] **`commit_observations`.** It calls `observations.commit(flip=OBSERVATIONS_ENTRY)` and judges the result with `landed_wrong_reason`. A commit as asked is `committed` and logged with its sha. A `CommitPointError`, `RecordError` or `OSError`, or a commit that landed wrong, is `D: the improvement observations were not committed: <cause>` and `not_committed`. It never parks, and it adds no observation about its own failure: the file is what failed.
- [ ] **`tick_observations`.** It ticks `OBSERVATIONS_ENTRY` alone through the shared code, with `commit_failure` for an error, as the statistics tick does. `ObservationsFunctions` is the `FunctionHost`, `OBSERVATIONS_FUNCTIONS` the table of the three names and their step-mode outcomes, and an unknown function is a `LookupError`.
- [ ] **The tests**, with a commit wrapper stub: the written entries and their order; a second write adding nothing; a derivation that raises, still `written`; a landed, a refused and a wrongly landed commit; a tick that lands, one already `[x]` but uncommitted, and one that is refused; a push that failed, logged and observed; and the table equal to the shipped graph's `vocabulary.functions`.

**Verification:**

- `tests/test_observations_step.py` passes.
- Read off the diff: every log line and observation text `host/statistics_step.py` produced before the move is still there or in `host/entry_ticks.py`, word for word, and no statistics suite is among the changed files.

**Deviations from plan:**

- **Assumption:** the plan gives no text for a failed push of a `Do` commit. `host/entry_ticks.py` → `PUSH_PROBLEMS` keeps the statistics problem word for word for `Ds` and uses "An improvement-observations commit could not be pushed" for `Do`. Reversible: it is one string, read by no code.
- **Assumption:** the plan gives no text for the landed commit's log line. It is `D: improvement observations committed: {sha} {subject}`, the form of the statistics line. Reversible: it is one string, read by no code.
