### Task 7 — Give `RunGatesFunctions` the `fix` arm and the loop's three functions

**Goal:** Answer G.0's `fix` arm by sending the walk into the loop, and run `pick_entry`, `advance_layer` and `commit_entry` against the current round's index.

**Depends on:** Task 1, whose graph routes `resolve`'s `fix` to `pick`, `pick`'s `done` back to `resolve`, `commit`'s `no_work` to `pick`, and `gates`' `round_cap` to a stop; and Task 4, whose `GateFixLoop.functions(j)` returns the round's `EntryLoopFunctions`.

**Where this task stops.** It writes no park. What a `round_cap` or a loop stop turns into is Task 8's. Task 8 also passes `fix_loop` in from `host/run_gates_run.py`; it defaults to `None` so that the existing constructor call there, which this task does not edit, still type-checks.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/tests/test_run_gates.py`

**Work:**

- [ ] **The arm and the cap line.** Replace `HAND_OFF_OUTCOME` with `FIX_OUTCOME: Final = "fix"`. `_resolve`'s `fix` arm narrates `FIX_LINE`, now `G: round {j}'s test fix plan has open findings; the driver fixes them`, and answers `Completed(FIX_OUTCOME)`. `ROUND_CAP_LINE` becomes `G: round {j} failed at the round cap of {cap}; the run parks`. The `round_cap` outcome itself is unchanged.
- [ ] **The functions.** Add `PICK_ENTRY`, `ADVANCE_LAYER` and `COMMIT_ENTRY`, imported from `host/entry_loop.py`, to `RUN_GATES_FUNCTIONS` with the step-mode outcomes `entry_loop.FUNCTIONS` gives them. The constructor takes a keyword `fix_loop: GateFixLoop | None = None`. On the `fix` arm each of the three runs through `fix_loop.functions(j).run(call)`, `j` resolved from the tree on that call; without a `fix_loop` it is `Failed("agent", "<function> at '<node>': no fix loop was given")`, before any effect. `RUN_GATES_EXEMPT` is unchanged.
- [ ] **Off the `fix` arm**, when the round has no open finding left:
  - `pick_entry` is `Completed("done")`, which is how the loop ends after the last commit;
  - `commit_entry` is `Completed("no_work")`: an answered commit park whose commit had already ticked the last finding then goes to `pick` and on, instead of parking again on an index with no open entry;
  - `advance_layer` is `Failed("agent", "advance_layer at '<node>': round <j> has no open finding")`.
- [ ] **The disagreement guard.** G.0 matches an open entry by `has_open_entry`, the loop by `read_readiness`, which is stricter. When `pick_entry` on the `fix` arm would answer `done`, answer `Failed("agent", "pick_entry at '<node>': <index> has an open entry its readiness list does not hold")`. Without it the walk would go `resolve` → `pick` → `resolve` for ever. Update the module docstring for all of this, its *"the one arm handed off"* sentence included.
- [ ] **`tests/test_run_gates.py`.** Rewrite the cases this falsifies: `test_the_table_binds_exactly_the_graphs_five_functions` (eight functions now, as a literal), `test_resolve_with_a_fix_plan_in_flight_hands_off_to_g4` (now `fix` and its line) and the last line of `test_a_fail_at_the_round_cap_is_round_cap`. Add: `pick_entry` answers `next` on an open round 1 and, with round 1 complete and round 2 open, picks from round 2; each of the three off-arm answers; each of the three functions on the `fix` arm with no `fix_loop`; the guard, over an index whose open entry is `1. [ ] **Fix 1** — a`; `commit_entry` on an open finding calls the wrapper with `--unit review_item --plan <round's index> --id <K>`.

**Verification:**

- `tests/test_run_gates.py` passes, and no case asserts `hand_off`.
- The configured type check passes with `host/run_gates_run.py` unedited.
- `git grep -n "HAND_OFF_OUTCOME" -- devscene-flow-host` prints nothing.

**Deviations from plan:** The plan gives the `commit_entry` wrapper call as `--unit review_item --plan <index> --id <K>`. The test asserts that call with `--require-work` appended, which `UnitNotes.require_work` adds whenever the commit is entered without a `pick_entry` in the same drive, as this case does.
