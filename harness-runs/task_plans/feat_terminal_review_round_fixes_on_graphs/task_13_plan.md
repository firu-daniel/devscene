### Task 13 — Prove the fixes' observations reach the round once

**Goal:** Prove that what went wrong in the fixes is in the branch's observations file once the round's own observations step is over, beside what went wrong in the planning, and that nothing is there twice.

**Depends on:** Task 7: `round_planning_run.py` with scripted implementers and reviewers, `take_over_observations`, which types `flow-walker.sh observations`, and `close_observations`, which plays the session's whole step at `R5o`.

**What is there.** The flow host keeps a typed round's entries in a record outside the checkout, for every call of the round. `Observations.hand_over` writes them into the branch's file and marks the record, and a later run drops them once `HEAD` holds `R5o` resolved. The fixes add entries through the same object, so no source change is expected.

**What the flow host makes no entry for.** A fix closed without work, and a unit that needed three or more review rounds: in a typed round the session derives both at `R5o` from committed files, as Task 17 has its instructions say.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`

**Work:**

- [ ] The cases on the planning end after `R3`, which is no longer ticked by hand.
- [ ] One case per kind of entry the fixes make: an agent that failed and went out again, one that ended in error, an overloaded return, a failed push, a blocker, the review limit, a refused commit, a held push, a STOP and a PAUSE. The typed entries are literals, and a headless drive over the same answers leaves the same ones, but for the differences the module's docstring already allows.
- [ ] A round with an entry from the planning and one from the fixes, in one session and in two: one call hands both over, in order, and a second call answers `observations: none`.
- [ ] A round that changed its route during the fixes, in each direction: every entry is there once.
- [ ] A fix closed as `prohibited`: the flow host's sections hold no entry for it, so the session's own does not repeat one.

**Verification:**

- The file at `HEAD` is read whole: any line no expected entry explains fails the case.
- The improvement observations file is in no fix's commit.
