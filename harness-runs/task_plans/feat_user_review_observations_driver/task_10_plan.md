### Task 10 — Let `ObservationsFunctions` serve a round's entry and closing block

**Goal:** Make the observations row's function host serve a user-review round: `write_closing_observations` writes the round's closing entries under the round's label, and `commit_observations` and `tick_observations` commit and tick `R5o`. A task run's three functions behave exactly as today.

**Depends on:**

- Task 6: `records/ledger.py` → `REVIEW_OBSERVATIONS_ENTRY` (`"R5o"`), which `flip_ledger_entry` accepts.
- Task 8: `host/observations.py` → `Observations.add_closing(label, category, problem, evidence, cost) -> bool`, which holds the entry under `label` after this drive's section, adds nothing when the label's block already has its heading, and keeps it out of the record and out of `finish`'s commit; and `Observations.commit(flip=…)`, which lands it.
- Task 9: `host/round_closing_observations.py` → `round_closing_label(repo_root, state_dir, branch, number) -> str` and `round_closing_entries(repo_root, state_dir, branch, number, log) -> tuple[ClosingEntry, ...]`, each `ClosingEntry` carrying `category`, `problem`, `evidence`, `cost`.

**Where this task stops.** Which round is active, and the walk, its re-entry and its exits, are Task 11's runner. Its graph's function names are the task graph's (Task 1), so `OBSERVATIONS_FUNCTIONS` serves both graphs unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`
- `devscene-flow-host/tests/test_observations_step.py`

**Work:**

- [ ] **The constructor.** `ObservationsFunctions` gains the keywords `entry: str = OBSERVATIONS_ENTRY` and `review_round: int | None = None`. Every flip, tick, `landed_wrong_reason`, `log_landed` and `report_push` call uses `entry` where it used `OBSERVATIONS_ENTRY`, so the round's commit is `--artifact observations --flip R5o --push` and its tick `--artifact ledger-flip --entry R5o --push`.
- [ ] **`_write` for a round.** With `review_round` given, it takes `round_closing_label` and `round_closing_entries` for that round, in one `asyncio.to_thread` call, and adds each entry through `add_closing` under that label; with none, it runs `closing_entries` and `add_once` as today. Any `Exception` stays one `NOT_WRITTEN_LINE`, and the answer is always `Completed(WRITTEN_OUTCOME)`.
- [ ] **The docstring** states both forms and names the round's derivation module under *"Deliberately not covered"* beside `host/closing_observations.py`.
- [ ] **`test_observations_step.py`**, its `_Run` gaining the two keywords and an active round 2 planted where a case needs it, every expected text a literal. With the round's conditions planted, `write` puts `# User-review fix round 2 — <title>` and its entries after the drive's section, as the file's last block, in condition order, and a second `write` adds nothing; an earlier `# Task run (Phase D)` block holding the same heading does not stop it, and is byte-identical afterwards. A derivation that raises is one `NOT_WRITTEN_LINE` and `written`. `commit` makes the one call `--repo <copy> --artifact observations --flip R5o --push`, and a refused one is `not_committed` with the file put back to `HEAD`'s text; `tick` makes `--artifact ledger-flip --entry R5o --push` and ticks `R5o`. Every existing case passes with its expectations unedited.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_observations_step.py` passes.
- `git grep -n "OBSERVATIONS_ENTRY" -- devscene-flow-host/src/devscene_flow_host/host/observations_step.py` shows it only as the default of `entry` and in its import.

**Deviations from plan:**

- `host/entry_ticks.py` → `PUSH_PROBLEMS` had no `R5o` key, so a round commit or tick whose push returned `pushed: failed` would have raised `KeyError` out of `report_push`. Added `REVIEW_OBSERVATIONS_ENTRY` with the `Do` entry's problem text (`An improvement-observations commit could not be pushed`), inside this layer's path but outside the plan's Targets; held by `test_observations_step.py` → `test_a_rounds_failed_push_is_observed`.
- **Assumption:** the round cases bind the `ObservationsTarget` with `closing_label=""`, the user-review engine's `CLOSING_LABELS` value, so the round's block is the file's last; `_Run` sets it from `review_round`. Reversible: one keyword in the test's `_Run`.
