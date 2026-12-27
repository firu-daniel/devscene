### Task 10 — Prove the update's observations reach the round once

**Goal:** Prove that what went wrong in the UI-test plan update is in the branch's observations file once the round's own observations step is over, beside what went wrong in the planning and the fixes, and that nothing is there twice.

**Depends on:** Task 5: `round_planning_run.py` with a scripted `ui-tests-plan-writer`, `take_over_observations`, which types `flow-walker.sh observations`, and `close_observations`, which plays the session's whole step at `R5o`.

**What is there.** The flow host keeps a typed round's entries in a record outside the checkout, for every call of the round, and `Observations.hand_over` writes them into the branch's file. The update adds entries through the same object, so no source change is expected.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`

**Work:**

- [ ] One case per kind of entry the update makes: a writer that failed and went out again, one that ended in error, an overloaded return, a failed push, questions, a blocker, the redo limit, a refused commit, a held push, a STOP and a PAUSE. The typed entries are literals, and a headless drive over the same answers leaves the same ones, but for the differences the module's docstring already allows.
- [ ] A round with an entry from the planning, one from the fixes and one from the update, in one session and in two: one call hands all three over, in order, and a second call answers `observations: none`.
- [ ] A round that changed its route during the update, in each direction: every entry is there once.

**Verification:**

- The file at `HEAD` is read whole: any line no expected entry explains fails the case.
- The improvement observations file is in no commit of the update.
- The docstring says that the entries after `RU` are still ticked by hand.
