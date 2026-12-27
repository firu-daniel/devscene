### Task 7 — Carry the shared planted round on to its gates

**Goal:** `round_planning_run.py` can take a round through its gates on both routes, and the suites written for the earlier parts of a round end where they did.

**Depends on:** Task 6. A typed round with `R4` open ends in `next: R4`. With it resolved the same call starts a gate round, prints `action: wait` while one runs, and ends in `action: done` with the first open entry after `RG`.

**What is there.** `RoundPlanningRun` ends a headless drive by a `STOP` its commit wrapper writes once `RU`, or `R3` without `qa`, is committed. Without `qa` a typed drive ended by itself at `next: RG`; it now goes on to the gates. `task_planning_run.py` plants both gate scripts through `fake_launcher.py` (`gates`, `finish_round`, `starts`), takes `--unit review_plan_file`, scripts the plan's writer and reviewer (`writes_fix_plan`, `checks_fix_plan`) and has `stops_after`. `terminal_docs_run.py`'s stand-in acts on `action: wait` for every engine and plays the interactive tests at `E`.

**Where this task stops.** It gives the support code and keeps the older suites green. Tasks 8 to 12 write the new cases.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/task_planning_run.py`, only where a helper both runs need moves or takes a gate key
- `devscene-flow-host/tests/test_round_planning_run.py` (new)
- the suites `test_terminal_round_agreement.py`, `test_terminal_round_interruptions.py`, `test_terminal_round_users_changes.py`, `test_terminal_fixes_agreement.py`, `test_terminal_fixes_interruptions.py`, `test_terminal_fixes_users_changes.py`, `test_terminal_ui_test_plan_interruptions.py` and `test_terminal_round_observations.py` beside it, only where a run's end changed

**Work:**

- [ ] Plant both gate scripts as `task_planning_run.py` does, with the same script of verdicts and the same count of starts by label. A round's labels are `review_<number>_round_<j>`.
- [ ] The commit wrapper takes `--unit review_plan_file` and `--unit review_item` over a round's test fix plan, with paths, subjects and body records from the real `unit-commit-lib.sh`. The kills, refusals, held pushes and lost branches that name a commit also take that plan and a fix of it, by gate round and number, and the tick of `RG`.
- [ ] Answers for the plan's writer and reviewer and for a test fix's implementer and layer reviewer, whose files lie under the round's own folders. `plant_updated` commits a round with every entry up to `R4` resolved, so that the first thing a drive starts is a gate round. A headless drive can end after `RG`'s commit.
- [ ] The stand-in session plays the interactive tests at `R4` too: it calls `tests` once, which ticks and commits `R4`, and types `run` again.
- [ ] The older suites: a typed drive that ended with `next: RG` now stops before the gates by the smallest change, the same `STOP` that ends the headless drive. No expected prompt, commit or file of theirs changes.

**Verification:**

- `test_round_planning_run.py`: the wrapper's two new forms against the real library; a start counted once; a pending round ended by the test; a kill before the tick of a test fix, after it and after the commit; the interactive tests played once.
- Each older suite this task edits passes. A case whose expectation moved for any reason but the run's end is reported as a deviation.
- The module docstring says where a drive stops with each option and what `plant_updated` commits.
