### Task 15 — Prove the run-complete row's place in the engine suite

**Goal:** Add the engine-level cases that hold the run-complete row's place in the drive:
- it runs after the clarification digest in the same drive, and its tick ends the drive with `done`;
- it is resolved once `D` is ticked;
- it reruns on a saved walk at `commit`;
- it never runs while `Dd` is open;
- its runner is handed the request's fields.

**Depends on:** Task 14, which adds to `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `RUN_COMPLETE_PHASE = Phase("task_run_complete", ("D",), "[complete-drive] ")`. It also wires it in `host/engine_run.py`: `_ROW_RUNNERS[RUN_COMPLETE_PHASE.flow]` calls `run_run_complete_row` (imported into `engine_run`'s namespace from `host/run_complete_run.py`), and `_resolved` treats the row as the statistics, observations and digest rows are treated, `D` resolved and no saved `Call` or function park. Monkeypatching `engine_run.run_run_complete_row` reaches the call, as the suite already patches `run_clarification_digest_row`.

**Story-wide facts this task acts on.**
- `NEXT_DONE` is `"done"`, the hand-off once no ledger entry is open.
- No row runs while an earlier open entry that no row owns precedes its first entry, so `Dd` open hands off at `Dd`.
- Use the real graph `cli/templates/scripts/flows/task_run_complete.graph.json`, read only, with the runner replaced by a fake that narrates under the row's prefix and ticks `D` or not, as the suite's statistics, observations and digest cases do.

### Targets

- `devscene-flow-host/tests/test_engine_run.py`: new cases, a table constant and the header.

**Work:**

- [ ] Add a `_COMPLETE_TABLE` constant holding `CLARIFICATION_DIGEST_PHASE` then `RUN_COMPLETE_PHASE`. Load the run-complete graph into the request's `graphs` the way the suite loads the digest graph (`_DONE_TABLE`'s helper).
- [ ] Cases, each over a ledger whose entries before `Dc` are resolved:
  - `Dc` open and `D` open: the fake digest runner ticks `Dc`, then the fake run-complete runner ticks `D`, in one drive, and the outcome is `EngineOutcome("handed_off", next_entry="done")` with the fakes' consumed pairs. The log carries `[run-drive] hand-off: next done`.
  - `Dc` `[x]` and `D` `[x]` with no saved walk: both rows narrate `[run-drive] phase … : resolved` in the suite's exact form, and no runner is called.
  - `D` `[x]` with an unfinished `Call` saved at `commit`: the run-complete runner is called.
  - `Dd` open before `Ds`, with the run-complete row in a table after the statistics row: the drive hands off `Dd` and the run-complete runner is never called.
  - The runner is handed the request's `branch`, `worktree`, `main_repo` and `environ`, asserted on the `RowRequest` the fake receives.
  - A fake run-complete runner returning `park`: the outcome is `park` and `D` stays open.
- [ ] Extend the module header's rule paragraph with these cases and add `run_run_complete_row` to the list of runners the suite monkeypatches. Change no existing expectation.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.

**Deviations from plan:**
- The `D` `[x]` saved-walk case is parametrized over a saved `Call` and a saved park at `commit`, as the suite's `Ds`, `Do` and `Dc` saved-walk cases are; the plan named the `Call` alone.
- The `Dd`-open case runs over the table `(_STATS_PHASE, CLARIFICATION_DIGEST_PHASE, RUN_COMPLETE_PHASE)`, parametrized over `Ds` open and `Ds` `[x]`: with `Ds` `[x]` the statistics and digest rows read resolved, so the hand-off at `Dd` comes from the run-complete row's own unowned-entry check.
- **Assumption:** the run-complete graph's saved walk at `commit` is reached by `start("check")`, `next("complete", "check")`, `next("written", "write")`, read off `cli/templates/scripts/flows/task_run_complete.graph.json`; reversible by changing the helper `_save_complete_walk_at_commit`.
