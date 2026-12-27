### Task 6 — Prove that an updated round goes straight on

**Goal:** `test_terminal_round_starts.py` holds that a fixed round goes to its update, that a round whose update is committed goes to its first open step and touches nothing, and that the session finds what it needs from there.

**Depends on:** Task 5: `round_planning_run.py` with `plant_fixed`, a scripted `ui-tests-plan-writer`, and drives that end after `RU` with `qa` on.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] The case with `qa` on that ended in `RU` goes on through the update and ends in `R4`.
- [ ] A round with `R3` resolved and `RU` open, typed again, hands out the writer first, with nothing asked. With a changed UI-test index of the user's on disk it asks about that file and starts no writer. The parametrized case over open entries loses its `RU` row to these two.
- [ ] A round with `RU` resolved, typed again with leftovers of an interrupted later step: a source file, a new file, a half-written test fix plan, a UI-test index with one test ticked, and a review file of an interactive test. It ends in the first open entry with no question, no agent and no commit, and every file keeps its bytes.
- [ ] A tick of `RU` that no commit holds is taken back and the update is made. Its plan change on disk is the user's and is asked about first. The rows for `R4`, `R5s` and `R5o` stay as they are.
- [ ] At the hand-off, on a fresh and on a resumed round, for a branch with a plan, one that had none, one with nothing to add and one with no UI: the ledger's marks, the plan at `HEAD` or its absence, no uncommitted file of the run's, and an answered pair of a later phase where it was. One round has `remote-skipped: qa` and `R4` `[-]` from a headless run: its plan is updated, `R4` stays `[-]`, and `next:` is `RG`. One with `phases.qa` off starts no writer.

**Verification:**

- Commits, ledger marks, prompts and files are compared with literals.
- An older round's update under way, with a newer review file there: the typed `run` finishes that update up to `RU` with the older round's ledger, and the newer round starts with the next `run`.
- Where the ledger is already the newer round's, because a headless run started it, the older round's unfinished update is not gone on with, and what it left in the plan's files is in no commit of the newer round.
- An agent CLI first on `PATH` fails a case when the typed route calls it.

**Deviations from plan:**

- **Assumption:** in the case where a headless run already started the newer round, that run is killed right after its ledger commit, and the branch had no UI-test plan before, so what the older update left is two untracked files. The typed run then asks about them before round 2's writer, and the user moves them away. Reversible: it is the set-up of one test case.
- Two files that are not the run's stay uncommitted at a hand-off and are named in their cases: the newer review file while the older round finishes, and the killed headless run's observations.
