### Task 6 — Read a round's phase facts

**Goal:** Read what each step of a round did, one field per step, so a source that cannot be read costs only its own field.

**Depends on:**

- Task 1: `REVIEW_QA_ENTRY` (`R4`), `REVIEW_DOCS_ENTRY` (`R5d`), `ROUND_COMPLETE_ENTRY` (`R5`) in `devscene_flow_host.records.ledger`, and `REVIEW_FIX_PLAN` (`{state_dir}`, `{branch}`, `{suffix}`, no extension) in `branch_artifacts`.
- Task 2: `STATISTICS_FAILURE_PROBLEMS`, the tuple of the four observation titles the statistics step writes on a failure, in `devscene_flow_host.records.statistics_failures`, which holds the titles only; `read_docs_targets(…, run=review_round_run(number))` in `records.docs_targets`.
- Task 4: `records/phase_ledger.py` → `PhaseLedger` (`gate(ids, phase)`, `outcome(terminal)`), `guarded`, `gates_passed(repo_root, config, branch, gate_key)`, `success_rate`, and the shared forms.
- Task 5: `records/review_round_scope.py` → `RoundScope` (`commits`, `paths`, `has_subject`, `text_now`), `added_headings`, `added_entries`, `added_digest_keys`.

**Where this task stops.** It returns values and words nothing: Task 8 renders them. Assumptions, dispositions, reviewer observations, dispatch additions and delivery are Task 7's.

### Targets

- `devscene-run-report/src/devscene_run_report/records/review_round_phases.py` (new)
- `devscene-run-report/tests/test_review_round_phases.py` (new)

**Work:**

- [ ] `read_review_round_phases(scope: RoundScope, config) -> ReviewRoundPhases`, a frozen dataclass with `outcome`, `fixes`, `ui_test_plan`, `qa`, `run_gates`, `docs`, `statistics`, `observations` and `digest`, each read through `guarded`. `outcome` is `PhaseLedger.outcome("R5")`. Every other field first asks `PhaseLedger.gate` over its entry: `R3`, `RU` (phase `qa`), `R4` (phase `qa`), `RG`, `R5d` (phase `docs`), `R5s`, `R5o`, `R5c`.
- [ ] `fixes`, `ui_test_plan` and `run_gates`:
  - `fixes`: from the fix-plan index at `HEAD`. `NoFindings` when it lists none, else `FindingsFixed(fixed, total)`. An index `HEAD` does not hold is a `RecordError`, never `NoFindings`.
  - `ui_test_plan`: `NoUiTestPlan` when `UI_TEST_INDEX` is absent on disk; else `UiTestPlanUpdated(tests)` when a round commit's subject is `chore: Add UI-test plan for <branch>`, otherwise `UiTestPlanUnchanged(tests)`. `tests` counts the index's `Test` entries.
  - `run_gates`: `gates_passed` under `review_gate_key(number)`.
- [ ] `qa`. Ask the gate over `R4` first. `Unresolved`, `NotEnabled` and `SeededSkipped` are returned as they are, whether or not the UI-test index exists. Where the gate answers `HeadlessSkipped` or gives no answer (`None`), an index absent on disk makes the field `NoUiTestPlan`, because then nothing is owed. With the index there, `HeadlessSkipped` is returned as it is, and no answer gives `QaPassed`. Only this round's QA folders count: `QA_REVIEW_FOLDER` and its `_<n>` siblings that hold a path in `scope.paths`. A folder holding `qa_review_0.md` is a failed round, so `round` is one more than those, `fixed` their `[x]` entries, and `blocked` the index's open `Test` ids. `round` is `0` only when the round has no QA folder and no blocked test, which means every test was already passing.
- [ ] `docs`, `statistics`, `observations` and `digest`:
  - `docs`: `read_docs_targets` for this round.
  - `statistics`: `StatisticsWritten` when a round commit's subject is `chore: Update branch statistics for <branch>`; else `NotWritten(cause)`, its cause `statistics_failure_cause` over the entries this round added to the observations file (`added_entries`). Define `statistics_failure_cause(text: str) -> str | None` in this module: the text after `- **evidence:** ` in the last entry whose `## ` line is one of `STATISTICS_FAILURE_PROBLEMS`, `None` when there is none.
  - `observations` and `digest`: `Written(count, path)` when this round added any; `NotCommitted(path)` when `HEAD` lacks the file and the disk has it; else `NothingAdded`. The observations count is `added_headings` with `## `, the digest's is `added_digest_keys`.
- [ ] Tests: one case per form of each field, on a branch that also has a task run and an earlier round whose figures differ; and, for each field, its source broken while the others stay whole. Also:
  - `qa` with no index on disk: `R4` `[-]` under `qa=false` is `NotEnabled("qa")`, `R4` `[ ]` is `Unresolved`, and `R4` `[-]` under `remote-skipped: qa` is `NoUiTestPlan`;
  - `statistics_failure_cause`: each of the four titles found, the last of two wins, an entry with another title ignored, no entry is `None`.

**Verification:**

- The docstring names, for each line form and subject read, the document or script that writes it, and says what a session alone knows and is not read here: a blocked test's cause, a stopped gate run, why a step wrote nothing.
- The new test file passes.

**Deviations from plan:**

- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py` is edited though it is not a target: its open-`Test`-ids expression is now the public `blocked_tests`, so both readers share it instead of copying it. Its behaviour is unchanged; its own suite, `tests/test_task_run_phases.py`, is deferred to the Run gates phase.
- **Assumption:** a QA folder "holds" `qa_review_0.md` when `HEAD` does, not the disk, because the layer reads a committed artifact at `HEAD`; reversible, one call in `_Round.qa`.
- **Assumption:** when the last statistics-failure entry has no evidence line, the cause is `None` and an earlier entry's is not used; reversible, one line in `statistics_failure_cause`.
