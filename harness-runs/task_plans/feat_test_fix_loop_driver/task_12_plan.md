### Task 12 — Describe the fix loop in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` true for the Run gates row after this branch.

**Depends on:** Tasks 3 to 10, which built what it describes: `host/fix_loop.py` (`gate_fix_row`, `fix_answers`, `open_fix_units`, `GateFixLoop`, `GateFixBoundary`), `round_cap_park` in `host/gates_parks.py`, the three loop functions in `RUN_GATES_FUNCTIONS`, `LoopRow.park_label` and `UnitAnswers`' `function_parks`, and `tests/core_agreement.py`'s check 18 `gate-stops`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The modules.** In `## The layers`' `host` row, and in the paragraph of `## What it reads, answers and keeps` that describes `host/run_gates.py` and `host/gates_dispatch.py`, add `host/fix_loop.py` with one clause on what it owns, and say that `gates_dispatch.py` passes the `implement` dispatch to it. Where the Run gates row's drive is described, add that a drive entering on the `fix` arm publishes and restores first, as the loop rows do.
- [ ] **The phase table paragraph.** "On the `task` engine the Run gates row's hand-off is therefore `D` after a `pass`, which ticks `G`, and `G` on every other route" becomes: `G` only when the launcher answers `in-session`. Keep the rule that a row ending at its own open entry is handed off at once.
- [ ] **The per-entry loop paragraph.** Add that the Run gates row walks the same loop over row `G.4`, whose index changes each round, so it has no `LOOP_ROWS` entry; that its parks name `Finding <K> of gate round <j>`; that `already_passing` closes the unit there and parks in every other row; and that its answered parks are held and consumed as the other rows' are.
- [ ] **Check 11 and the checks after it.** Add `pick_entry`, `advance_layer` and `commit_entry` to the list `RUN_GATES_FUNCTIONS` binds. Say that check 10 skips that graph's `implement` node, which check 16's clauses hold instead, and add check 18.

State each fact once, where the README already covers that subject. Do not restate the graph's routes.

**Verification:**

- `git grep -nE "on every other route" -- devscene-flow-host/README.md` prints nothing.
- Every module, function and check name in the diff exists in the tree under that spelling.
