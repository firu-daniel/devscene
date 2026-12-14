### Task 13 — Name the observations ledger entry and let the driver tick it

**Goal:** Give the flow host the constant for the ledger's `Do` entry and allow `flip_ledger_entry` to tick it.

**Where this task stops.** The ledger template already seeds the line `- [ ] Do.     Improvement observations resolved …` (`host/ledger_templates/task.md`), so it does not change. The row that owns the entry is Task 20's, and the watcher's mirror of the constant is Task 14's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] **The constant.** `OBSERVATIONS_ENTRY: Final = "Do"` after `STATISTICS_ENTRY`, on one line and in that exact form: Task 14's test reads it with a pattern. Its comment names the template line, as its neighbours' do.
- [ ] **The tick.** `_FLIPPABLE_ENTRIES` gains it, and `flip_ledger_entry`'s refusal message and docstring name `Do` after `Ds`.
- [ ] **The tests.** `test_ledger.py` pins the constant to the template's id. `test_commit_points.py` ticks a `Do` line, leaves a resolved one alone, and quotes the new refusal message; `Dc` is still refused.

**Verification:**

- `tests/test_ledger.py` and `tests/test_commit_points.py` pass.
