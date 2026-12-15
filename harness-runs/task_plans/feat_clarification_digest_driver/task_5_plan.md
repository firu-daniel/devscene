### Task 5 — Name the clarification-digest ledger entry and let the driver tick it

**Goal:** Give the flow host the constant for the ledger's `Dc` entry and allow `flip_ledger_entry` to tick it.

**Where this task stops.** The ledger template already seeds the line `- [ ] Dc.     Clarification digest resolved …` (`host/ledger_templates/task.md`), so it does not change. The row that owns the entry is Task 12's, and the watcher's mirror of the constant is Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] **The constant.** `CLARIFICATION_DIGEST_ENTRY: Final = "Dc"` after `OBSERVATIONS_ENTRY`, on one line and in that exact form: Task 6's test reads it with a pattern. Its comment names the template line, as its neighbours' do.
- [ ] **The tick.** `_FLIPPABLE_ENTRIES` gains it, and `flip_ledger_entry`'s refusal message and docstring name `Dc` after `Do`: `… C, G, Ds, Do or Dc, not '<entry>'`.
- [ ] **The tests.** `test_ledger.py` pins the constant to the template's id. `test_commit_points.py` ticks a `Dc` line and leaves its neighbours open, leaves a resolved one byte-identical, and quotes the new refusal message. The case that expected `Dc` to be refused now expects that of `D`. Both headers say so.

**Verification:**

- `tests/test_ledger.py` and `tests/test_commit_points.py` pass.
