### Task 15 — Prove the planning's observations reach the round once

**Goal:** Prove that what went wrong up to the committed fix plan is in the round's observations at its end, on either route and after any change of route, and that nothing is there twice.

**Depends on:**

- Task 8: `Observations.hand_over()` and the `handed_over` mark.
- Task 10: `devscene-flow-walker observations --branch <branch>`, printing `observations: <n> added to <path>` or `observations: none`.
- Task 11: `round_planning_run.py`.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] `round_planning_run.py`: a stand-in for the session's own step at `R5o`. It calls the verb, adds one block under `# User-review fix round <n>`, and commits the file with `R5o` ticked.
- [ ] One case per kind of entry a headless drive makes up to the plan: an agent that failed and went out again, one that ended in error, an overloaded return, a push that failed, a park, and work redone after a resume. The typed round's file holds each once after the step. The session table's `-` for duration and cost, and the missing count of refused calls, are asserted as the differences they are.
- [ ] A round interrupted and typed again twice before the hand-off, and one typed again during the fixes: one section per typed start that noticed something, no entry twice.
- [ ] Changes of route: a session hands over to a headless run before `R5o`, and a headless run to a session. The headless run's own step then writes the entries, or the verb does, never both.
- [ ] The next round after a finished one, on either route: its file gains nothing of the round before, also when a person has taken those entries out of the file. A round whose own step failed at its commit and was ticked alone loses them, which is asserted as today's best-effort rule.

**Verification:**

- Each case counts the `## ` headings in the committed file and compares them with a literal list.
- No case has an observations commit on the typed route before the session's own.

**Deviations from plan:**

- The comparison with a headless drive leaves out one entry the plan does not name: `A STOP file ended the run`. `round_planning_run.py` ends a headless drive after the plan with that file, so the entry comes from the stand-in, and each headless case asserts it.
- **Assumption:** the fixes and the later entries are ticked by hand before `R5o`, on both routes, since the planted wrapper commits no fix. Reversible: one helper in the new suite.
- **Assumption:** the step that fails at its commit is planted over a finished task run, so the file is tracked and the session puts it back. A file that was never committed stays on disk by the session's instructions, and its entries are then not lost. Reversible: one line of that case.
