### Task 12 — Prove that a new round starts, and a planned one goes straight on

**Goal:** Prove that a typed round starts correctly over whatever the branch's earlier runs left, and that the session finds at the hand-off everything it needs for the fixes.

**Depends on:** Task 11: `round_planning_run.py`, which plants and drives a round on either route and gathers `outcome_of(run)`.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] `round_planning_run.py`: plant a finished task ledger with its saved walks, and a finished round with the walks of every row, once as a headless run leaves them and once as a session does, which leaves no walk after fix planning.
- [ ] A first round over a finished task run, and a second round over a finished first one, each after a headless and after a typed one. The new ledger names the new round and carries over every `screened:` line, an unchanged file is not screened again, and no older walk is left.
- [ ] A headless run that takes over such a typed round after its hand-off starts at `R3` with its first finding, and never with a finding of an older round.
- [ ] A round already planned: with `R3` open, with some findings ticked, and with `R3` to `RG` resolved, `run` goes to the first open entry with no writer or gate started and no fix-plan commit made. With uncommitted work of an interrupted fix, the user is asked first.
- [ ] What the session needs is there at the hand-off, on a fresh and on a resumed round, and with no findings too: the round's number in the ledger's first line, the index and the folder of that round at `HEAD`, an empty readiness list for no findings, a tree with no tracked change, and the open pairs of later phases still in place.

**Verification:**

- Every case states the ledger's first line, its marks and the commit subjects as literals.
- A file at the older round's path is neither changed nor committed by the new one, except as `ucl_artifact` stages the shared folders, where nothing in it changed.

**Deviations from plan:**

- "No older walk is left" is asserted for the rounds' own walks. After a finished task run the thirteen `task_*` walks stay, byte for byte: `engine_run.py` → `_run_start` discards the walks of the `user_review` table alone, on both routes, and no round reads a task's walk. The case asserts that they are unchanged.
- **Assumption:** a finished run is planted as files and saved walks at each graph's end, not driven there, because no planted wrapper runs a whole round on both routes. Reversible: only `plant_finished_task` and `plant_finished_round` know it.
- **Assumption:** the headless run that takes over ends at the first implementer's blocker, since `round_planning_run.py`'s commit wrapper commits no fix. Its prompt and its question name the finding and the round. Reversible: one scripted answer.
- With no findings the round has no folder at `HEAD`, since git holds no empty folder. The case asserts the index alone.
- `tests/test_terminal_round_agreement.py`, which imports the edited `round_planning_run.py`, was typechecked here but not run: *deferred to the Run gates phase*.
