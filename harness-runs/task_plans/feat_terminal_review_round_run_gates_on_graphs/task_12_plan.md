### Task 12 — Prove the gates' observations reach the round once

**Goal:** Prove that what went wrong in a round's gates is in the branch's observations file once the round's own observations step is over, beside what went wrong in the planning, the fixes, the UI-test plan update and the interactive tests, and that nothing is there twice.

**Depends on:** Task 7: `round_planning_run.py` with planted gates and a stand-in session that plays the interactive tests, `take_over_observations`, which types `flow-walker.sh observations`, and `close_observations`, which plays the session's whole step at `R5o`.

**What is there.** The flow host keeps a typed round's entries in a record outside the checkout, for every call of the round, and `Observations.hand_over` writes them into the branch's file. The gates add entries through the same object. A round is now driven by two typed `run`s, before and after the interactive tests, and `Observations.start` takes the first one's entries over from the record. So no source change is expected. When a case fails for a reason in the source, fix it in `devscene-flow-host/src/devscene_flow_host/host/observations.py` and report it as a deviation.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`

**Work:**

- [ ] One case per kind of entry the gates make: an agent that failed and went out again, one that ended in error, an overloaded return, a failed push, questions, a blocker, the review limit, the fifth failed round, a refused commit, a held push, a STOP and a PAUSE. The typed entries are literals, and a headless drive over the same answers leaves the same ones, but for the differences the module's docstring already allows.
- [ ] A round with one entry from each part the flow host drives and one the session noted of the interactive tests, in one session and in two: one `observations` call hands the flow host's entries over, in order, the session adds its own, and a second call answers `observations: none`.
- [ ] A round that changed its route during the gates, in each direction: every entry is there once.

**Verification:**

- The file at `HEAD` is read whole: any line no expected entry explains fails the case.
- The improvement observations file is in no commit of the gates.
- The docstring says that the entries after `RG` are still ticked by hand, and lists the gates among the parts whose entries are handed over.

**Deviations from plan:**

- The plan asks for one case per kind of entry. In the gates the writer's questions, the fifth failed round, a refused commit, a held push the gates ask about and a PAUSE make no entry of their own on either route: `host/review_gates_exits.py` writes those parks, and `act_on_halt` that pause, without an observation. Their cases assert that the session table is all there is. No source was changed, since both routes agree.
- **Assumption:** that silence is intended and not a defect to fix here. Reversible: an entry added later is one more literal in each of those cases.
- Added a case for a push still held after the first answer, which the next start asks about and which does have an entry. It holds a fix's push: a headless drive of `round_planning_run.py` ends as `RG`'s tick lands, before that tick's push.
- One more difference between the routes is in the docstring: a headless drive that noticed nothing and made the file leaves its bare heading. No entry differs.
