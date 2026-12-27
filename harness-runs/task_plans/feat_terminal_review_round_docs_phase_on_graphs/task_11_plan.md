### Task 11 — Prove the docs phase's observations reach the round once

**Goal:** Prove that what went wrong in a typed round's documentation phase is in the branch's observations file once the round's own observations step is over, beside what went wrong in the earlier parts, and that nothing is there twice.

**Depends on:** Task 6: `round_planning_run.py` with a documentation phase, `take_over_observations`, which types `flow-walker.sh observations`, and `close_observations`, which plays the session's whole step at `R5o`.

**What is there.** The docs functions add their entries to the same `Observations` object as the other rows. A typed round keeps it in a record outside the checkout for every call, and `Observations.hand_over` writes it into the branch's file. So no source change is expected. When a case fails for a reason in the source, fix it in `devscene-flow-host/src/devscene_flow_host/host/observations.py` and report it as a deviation.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`

**Work:**

- [ ] One case per kind of entry the phase makes: a failed survey, a list that cannot be read, a list that was not committed, a document that was skipped, one whose commit was refused, an instruction an agent reported, an agent that failed and went out again, an overloaded return, a failed push, a held push and a STOP. The typed entries are literals, and a headless drive over the same answers leaves the same ones, but for the differences the module's docstring already allows.
- [ ] A round with one entry from each part the flow host drives and one the session noted of the interactive tests, in one session and in two: one `observations` call hands the flow host's entries over, in order, the session adds its own, and a second call answers `observations: none`.
- [ ] A round that changed its route during the documentation phase, in each direction: every entry is there once.

**Verification:**

- The file at `HEAD` is read whole: any line no expected entry explains fails the case.
- The improvement observations file is in no commit of the documentation phase.
- The docstring lists the documentation phase among the parts whose entries are handed over, and says that only the entries after `R5d` are ticked by hand.
