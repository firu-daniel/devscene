### Task 7 — Carry the shared planted round on to its gates

**Goal:** `round_planning_run.py` can take a round through its gates on both routes, and the suites written for the earlier parts of a round end where they did.

**Depends on:** Task 6. A typed round with `R4` open ends in `next: R4`. With it resolved the same call starts a gate round, prints `action: wait` while one runs, and ends in `action: done` with the first open entry after `RG`. Task 5's rule on a newer review file: with `R3` and `RU` resolved (`[x]` or `[-]`) and `RG` open in `HEAD`, a fresh typed `run` goes by the ledger's round and leaves the newer file alone. Once `RG` is resolved in `HEAD`, the next fresh typed `run` starts the newer round.

**What is there.** `RoundPlanningRun` ends a headless drive by a `STOP` its commit wrapper writes once `RU`, or `R3` without `qa`, is committed. Without `qa` a typed drive ended by itself at `next: RG`; it now goes on to the gates. `task_planning_run.py` plants both gate scripts through `fake_launcher.py` (`gates`, `finish_round`, `starts`), takes `--unit review_plan_file`, scripts the plan's writer and reviewer (`writes_fix_plan`, `checks_fix_plan`) and has `stops_after`. `terminal_docs_run.py`'s stand-in acts on `action: wait` for every engine and plays the interactive tests at `E`.

**Where this task stops.** It gives the support code and keeps the older suites green. Tasks 8 to 12 write the new cases.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/task_planning_run.py`, only where a helper both runs need moves or takes a gate key
- `devscene-flow-host/tests/test_round_planning_run.py` (new)
- the suites `test_terminal_round_agreement.py`, `test_terminal_round_interruptions.py`, `test_terminal_round_users_changes.py`, `test_terminal_fixes_agreement.py`, `test_terminal_fixes_interruptions.py`, `test_terminal_fixes_users_changes.py`, `test_terminal_ui_test_plan_interruptions.py`, `test_terminal_ui_test_plan_users_changes.py` and `test_terminal_round_observations.py` beside it, only where a run's end changed, or where a case expected the next `run` to start a newer round while `RG` is open

**Work:**

- [ ] Plant both gate scripts as `task_planning_run.py` does, with the same script of verdicts and the same count of starts by label. A round's labels are `review_<number>_round_<j>`.
- [ ] The commit wrapper takes `--unit review_plan_file` and `--unit review_item` over a round's test fix plan, with paths, subjects and body records from the real `unit-commit-lib.sh`. The kills, refusals, held pushes and lost branches that name a commit also take that plan and a fix of it, by gate round and number, and the tick of `RG`.
- [ ] Answers for the plan's writer and reviewer and for a test fix's implementer and layer reviewer, whose files lie under the round's own folders. `plant_updated` commits a round with every entry up to `R4` resolved, so that the first thing a drive starts is a gate round. A headless drive can end after `RG`'s commit.
- [ ] The stand-in session plays the interactive tests at `R4` too: it calls `tests` once, which ticks and commits `R4`, and types `run` again.
- [ ] The older suites: a typed drive that ended with `next: RG` now stops before the gates by the smallest change, the same `STOP` that ends the headless drive. This includes `test_an_edit_of_the_plan_made_before_a_session_takes_over_is_put_back` in `test_terminal_ui_test_plan_users_changes.py`, whose headless ledger has `R4` `[-]`. Up to that stop, no expected prompt, commit or file of theirs changes. The cases that expected the next `run` to start the newer round are the second change:
  - They are the callers of `_assert_updated_and_the_next_run_starts_the_newer_round` in `test_terminal_ui_test_plan_users_changes.py` and of `_assert_the_next_run_starts_the_newer_round` in `test_terminal_fixes_users_changes.py`, in both kinds of checkout.
  - Each such case either asserts that the next `run` stays with round 1, or commits a ledger with `RG`, and `R4` where it is open, resolved and then asserts that the next `run` starts round 2. Each of the two suites has at least one case of each kind.
  - The helpers' names and the two module docstrings, which say that the newer round starts with the next `run`, say when it starts now.

**Verification:**

- `test_round_planning_run.py`: the wrapper's two new forms against the real library; a start counted once; a pending round ended by the test; a kill before the tick of a test fix, after it and after the commit; the interactive tests played once.
- Each older suite this task edits passes. A case whose expectation moved for any reason but the run's end, or Task 5's rule on a newer review file, is reported as a deviation.
- The newer-review-file cases of the two suites assert the round in the ledger's first line after the next `run`: round 1 while `RG` is open in `HEAD`, round 2 once it is resolved there.
- The module docstring of `round_planning_run.py` says where a drive stops with each option and what `plant_updated` commits.

**Deviations from plan:**

- `test_terminal_round_observations.py`: the `STOP` that ends a typed drive before the gates is an entry of that drive, as it already was of a headless one, so the typed cases without open interactive tests expect one entry more. Where a round is typed again with `R3` or `RU` already committed, no commit writes that `STOP`; those cases let the gates pass instead, which adds no entry, so their expected `observations: none` stays.
- The interruption suites, for the same reason: a round taken up with the last entry before the gates already committed goes on to the gates, whose unscripted script refuses, and the typed cases expect that question, as the headless ones already expected that park.
- With `RG` open, a newer review file dropped during the fixes is screened by the next `run`, which stays with round 1. The case in `test_terminal_fixes_users_changes.py` expects that one screen.
- **Assumption:** the shared run hides its planted gate script from git by the run copy's `core.excludesFile`, not `info/exclude` as `task_planning_run.py` does, because a case of `test_terminal_ui_test_plan_users_changes.py` writes that file. Reversible: it is one setting of the planted copy.
- `test_task_planning_run.py` and the other suites that import `task_planning_run.py` or `terminal_docs_run.py`, whose helpers gained a `gate_key` with the old value as default and the `R4` hand-over, were not run: this task edits none of them. Deferred to the Run gates phase. `test_terminal_round_starts.py`, which ends at `next: RG`, is Task 8's, was not run either, and is expected to fail until then.
