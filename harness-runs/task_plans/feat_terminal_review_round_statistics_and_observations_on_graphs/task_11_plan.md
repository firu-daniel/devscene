### Task 11 — Hold the two typed steps equal to the headless ones

**Goal:** Prove that for the same branch and the same agent answers a typed round and a headless one send the statistics writer the same prompt and leave the same statistics, ticks, ledger entries and commits, up to the tick of `R5o`.

**Depends on:** Task 6: `plant_documented`, the wrapper's `statistics-update` and `observations` forms with their refusals and held pushes, `drive_headless(until="R5o")`, the stand-in session, and `outcome_of` with `assert_same_outcome`, which keeps the observations file apart.

**The model to follow** is `test_terminal_closing_agreement.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_closing_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted round headless and one typed, then compares the two outcomes field by field. The first is a first round over a task run's statistics; one more is a second round over a first one's, whose prompt and commits must be its own.
- [ ] What goes wrong without stopping the round, each with a `note:` in the typed one: a writer that wrote nothing, one that left the file unchanged, one that wrote no file, one that failed three times, a refused commit of the statistics, a refused commit of the observations, and a push that failed.
- [ ] The questions, asked and answered on both routes: a refused tick of `R5s` and of `R5o`, a tick that landed wrong, and a held push of the statistics and of the observations.
- [ ] Both routes write the same entries under the round's label. Which other differences the observations files have is Task 8's suite; here one case names them and asserts that nothing else differs.
- [ ] One case that adds a byte to the writer's prompt and shows that the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and the writer was printed in an `action: dispatch`.
- The prompt, paths, subjects and ticks are literals beside the comparison, never taken from the code under test.
- A difference between the routes that must stay is a literal in the module docstring with its reason, and is asserted.
- A failure or a question is run for one of the two steps only, where both steps reach it through the same function, `tick_entry` or `report_push` for example, unless the entry named in it is what the case proves.

**Deviations from plan:**

- **A defect found and not fixed.** The observations' commit and the tick of `R5o` are both refused in one typed call, on a branch whose `HEAD` has no observations file. `Observations.put_back` leaves the untracked file with the round's block in it. The next call no longer holds that block's entries, so `Observations.finish` takes it for a change of the user's, logs `EDITED_LINE`, and the round is handed over with its observations uncommitted. A headless round commits them. The fix is in `devscene-flow-host/src/devscene_flow_host/host/observations.py`, which this task's targets do not list and Task 13's do. The suite's case has the file at `HEAD`, where both routes agree, and its docstring names the other one as not covered.
- Three files beside the target changed. `round_planning_run.py` can now refuse several commits in one run, which the refused tick of `R5o` needs, and has `answer_instead` and `stop_at_the_answer`, moved from `test_terminal_review_docs_agreement.py` so that the new suite does not copy them. `test_round_planning_run.py` has a case each for the refusals and for `answer_instead`.
- The other suites over `round_planning_run.py` were not run: deferred to the Run gates phase. Their use of `refuse_commit_of` and `take_commits` was checked by reading.
- One difference more than the plan expects is allowed and asserted: after a refused tick a headless start commits the tick with the ledger as it is on disk, before the answer's screen, and a typed one makes it after the screen. It stays, because headless runs behave as before.
- The second round's prompt has the same text as the first one's, because the core's dispatch block names all review files and no round. The case asserts the round's own dispatch, statistics, commits and label.
