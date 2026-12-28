### Task 11 — Hold the two typed steps equal to the headless ones

**Goal:** Prove that for the same branch and the same agent answers a typed round and a headless one send the statistics writer the same prompt and leave the same statistics, ticks, ledger entries and commits, up to the tick of `R5o`.

**Depends on:** Task 6: `plant_documented`, the wrapper's `statistics-update` and `observations` forms with their refusals and held pushes, `drive_headless(until="R5o")`, the stand-in session, and `outcome_of` with `assert_same_outcome`, which keeps the observations file apart.

**The model to follow** is `test_terminal_closing_agreement.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_closing_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted round headless and one typed, then compares the two outcomes field by field. The first is a first round over a task run's statistics; one more is a second round over a first one's, whose prompt and commits must be its own.
- [ ] What goes wrong without stopping the round, each with a `note:` in the typed one: a writer that wrote nothing, one that left the file unchanged, one that wrote no file, one that failed three times, a refused commit of the statistics, a refused commit of the observations, and a push that failed.
- [ ] The questions, asked and answered on both routes: a refused tick of `R5s` and of `R5o`, a tick that landed wrong, and a held push of the statistics and of the observations.
- [ ] Both routes write the same entries under the round's label. Which other differences the observations files have is Task 8's suite; here one case names them and asserts that nothing else differs.
- [ ] One case that adds a byte to the writer's prompt and shows that the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and the writer was printed in an `action: dispatch`.
- The prompt, paths, subjects and ticks are literals beside the comparison, never taken from the code under test.
- A difference between the routes that must stay is a literal in the module docstring with its reason, and is asserted.
- A failure or a question is run for one of the two steps only, where both steps reach it through the same function, `tick_entry` or `report_push` for example, unless the entry named in it is what the case proves.
