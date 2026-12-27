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

**Deviations from plan:**

- The plan has the two routes leave the same entries but for the differences the module's docstring already allowed. There is one more: when an interrupted fix left files outside the state directory, a headless drive adds what its restore put back to `Work was redone after a resume`, and a session does not. The task run already has it (`devscene-flow-host/tests/test_terminal_observations_agreement.py` → `test_a_stop`, `test_an_interrupted_agent`). The interrupted fixes in this suite leave no such files, and the docstring lists the difference under *"Deliberately not covered"*.
- `test_a_round_typed_again_during_the_fixes` no longer uses a modified file: with `R3` ticked by the run, the next start asks nothing about one. It now leaves a fix's blocker open, has it asked again, answers it, and types the round once more.
