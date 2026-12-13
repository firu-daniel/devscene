### Task 13 — Record the decisions and the macOS pass in `docs/flow-graph-walker.md`

**Goal:** Add this branch's dated entry to the Run gates row's record, and move the macOS passing round from owed to shown.

**Depends on:** Tasks 1 to 11, whose behaviour it records.

### Targets

- `docs/flow-graph-walker.md` — `### Phase G — the Run gates row` only.

**Work:**

- [ ] **A `**Changed 2026-12-13 (`feat_test_fix_loop_driver`).**` entry**, after the 2026-12-12 one and before **Not yet run.**: the driver now runs G.4 and G.5 and raises the round-cap park. It names the new graph nodes (`pick`, `implement`, `advance`, `commit`, `fix_push`) and `host/fix_loop.py`, says which 2026-12-09 and 2026-12-11 bullets it supersedes (**Every route but `pass` hands off at `G`.**, **The round-cap seam.**, and the hand-off half of **After G.3 the graph returns to `resolve`.**), and ends with the hand-off now: `D` after a `pass`, and `G` only on the launcher's `in-session`. The earlier entries are not edited.
- [ ] **Its decisions, each with its reason:**
  - the loop is copied into this graph, not a second row, because `G` is Phase G's only ledger entry;
  - the round's index is read from the tree on every call, so a second round walks its own plan;
  - a park names its finding with its round, because finding numbers repeat and one drive can walk two rounds;
  - `already_passing` closes a finding here and parks elsewhere, because only row `G.4` runs a named test that an earlier fix may have cleared;
  - a drive entering on the `fix` arm publishes and restores the run copy first, and PAUSE and the time check wait for a finding's commit, so an interrupted fix is re-run whole;
  - the round-cap park is the driver's, and an answer alone leads to the same `fail`, because the launcher reuses a finished verdict while nothing outside the state directory changed;
  - no fallback or migration for a run paused or parked earlier, because the graph-driven run phases are not released to any adopter (task prompt).
- [ ] **The macOS pass, in **Not yet run.**** Add: the *Fix gates park round naming* run (`fix_gates_park_round_naming`, PR #596) showed a round that passes on the driver on macOS on 2026-12-13: the driver started round 1, the launcher answered `pending`, the round ended in `pass`, and the driver ticked `G` and handed off at `D`. Say it is as this branch's task prompt reports it, name `harness-runs/flow_progress/fix_gates_park_round_naming_progress.md`, its `G` entry `[x]`, as evidence, and write "No figure is recorded." Remove "a round that passes on the driver and" from the macOS item of the owed list, keeping its PAUSE check.
- [ ] **The rest of the owed list stays owed.** One item changes wording only: the driver walk of G.2 and G.3 can no longer end with "the hand-off at `G` to G.4", so it ends with the plan's findings fixed and the next round's gates run on the driver. Add one new owed item: a round-cap park raised by the driver. Neither is claimed as shown.

**Verification:**

- `git diff` adds no duration, count of minutes or cost, and changes no line of the 2026-12-09, 2026-12-10, 2026-12-11 and 2026-12-12 entries.
- Every owed check present before the edit is still in the list, but for the macOS passing round.
- Every symbol, file and PR number the entry cites exists in the tree or in `git log`.
