### Task 6 — Carry the shared planted round on to its docs phase

**Goal:** `round_planning_run.py` can take a round through its documentation phase on both routes, and the suites written for the earlier parts of a round end where they did.

**Depends on:** Task 5. A typed round goes from the gates' pass to the documents in one call and ends in `action: done` with the first open entry after `R5d`. Task 4's rule on a newer review file: with `R3`, `RU` and `RG` resolved and `R5d` open in `HEAD`, a fresh typed `run` goes by the ledger's round. Once `R5d` is resolved there, the next one starts the newer round.

**What is there.**

- `RoundPlanningRun` plants a round with `phases.docs` off. `plant_updated` commits one whose first step is a gate round. `drive_headless(until="RG")` ends a headless drive by a `STOP` its commit wrapper writes.
- `task_planning_run.py` has the documentation phase for a task run: the documents of `docs_drive_run.py` in the base commit, the wrapper's `docs-targets` and `docs-document` forms over the real `unit-commit-lib.sh`, and the agents' answers `surveys_documents`, `surveys_nothing`, `writes_document`, `reviews_document`, `finds_docs_off` and `blocks`.
- `terminal_docs_run.py`'s stand-in session acts on every action, whatever the engine.

**Where this task stops.** It gives the support code and keeps the older suites green. Tasks 7 to 11 write the new cases.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/task_planning_run.py`, only where a helper both runs need moves or takes an argument
- `devscene-flow-host/tests/test_round_planning_run.py`
- the suites beside it that drive a round with `phases.docs` on or end at `next: R5d`, only where a run's end changed

**Work:**

- [ ] `RoundPlanningRun` takes `docs` and `index`, as `TaskPlanningRun` does. The base branch then holds the documents, and the ledger records `docs=true` with `R5d` open. The branch's `changed` files decide whether a survey is needed.
- [ ] `plant_gated` commits a round with every entry up to `RG` resolved, so that the first agent out is the survey's. It takes the sections the target list already holds: none, a task run's, or an earlier round's, each with its `surveyed` commit and with open, written or skipped targets.
- [ ] The commit wrapper takes `docs-targets` and `docs-document`. The kills, refusals, held pushes and lost branches that name a commit also take the list's first commit, a document's by its path, a skipped target's, and the tick of `R5d`.
- [ ] The docs agents' answers for a round, shared with `task_planning_run.py` and not copied. `drive_headless(until="R5d")` ends a headless drive once `R5d` is committed.
- [ ] `test_round_planning_run.py` covers what this task adds.

**Verification:**

- `test_round_planning_run.py`: each new wrapper form against the real library, a refused document that is no regular file, a kill before and after a document's commit, and the planted sections read back by `records/docs_targets.py`.
- Each older suite this task edits passes. A case whose expectation moved for any reason but the run's end is reported as a deviation.
- The module docstring of `round_planning_run.py` says where a drive stops with each option and what `plant_gated` commits.

**Deviations from plan:**

- `task_planning_run.py` is unchanged: its docs answers name no run and no round, so a round's suites import them as they are.
- `test_terminal_round_starts.py` → `test_one_command_goes_from_the_review_file_to_the_step_after_the_gates`: the four cases with the docs phase on expected `next: R5d`. They now run inside `stops_after("RG")` and expect `action: stopped`, `reason: stop`, because the run's end moved. No other expectation changed.
- **Assumption:** `refuse_commit_of` also takes `times`, since the docs phase tries a refused document again inside one call, so a refusal lifted by `take_commits` cannot be a single one. Reversible: an optional argument of a test helper.
- A push that finds the branch deleted is not asked about after a docs commit, unlike after a fix's: the flow host logs `D: the push did not land: gone` and goes on. The new case asserts that line.
- **Evidence downgrade:** the other round suites that import `round_planning_run.py` were not run over the change, since this task edits none of them. That they stay green rests on their runs planting `docs=False`, and is deferred to the Run gates phase. A run of them started before the edits did not finish and counts as no evidence.
