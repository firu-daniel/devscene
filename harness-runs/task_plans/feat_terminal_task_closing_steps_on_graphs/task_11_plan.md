### Task 11 — Hold typed closing steps equal to headless ones

**Goal:** Prove that for the same branch and the same agent answers, a typed run and a headless one send the statistics agent the same prompt and leave the same statistics, digest, ticks, ledger entries, end-of-run fixes and commits.

**Depends on:** Task 9: the planted run with `closes`, `commit_docs`, `checks`, the statistics writer's answers, the fake summary script, `drive(until="D")`, the stand-in session, and `outcome_of` with `assert_same_outcome`.

**Where this task stops.** The text of the observations is Task 12's. Here their file is left out of the comparison, as `outcome_of` already does.

### Targets

- `devscene-flow-host/tests/test_terminal_closing_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted run headless and one typed, then compares the two outcomes field by field: a run that asked nothing; one with answered questions to digest; one with checks that pass; one whose check fails, is fixed and passes; one with no check configured.
- [ ] What goes wrong without ending the run, each step in turn: the writer returns `not_written`, fails three times or writes no file; the commit of the statistics, the observations, the digest or the summary is refused; the summary script fails; a push fails. Both runs reach the tick of `D`, and the typed run printed a `note:` that names the cause.
- [ ] What both ask, asked and answered on both routes: a failed completion check, by an open entry and by a changed `phases.*` value; a refused commit of each tick; a held push; a check that cannot be run, one that still fails after its fix, and fixes whose commit is refused twice.
- [ ] One case from the task prompt to `action: done` in one session with the documentation phase on, and one with it off. In both the user types one command, and nothing between the gates and the end.
- [ ] One case that adds a byte to the writer's prompt and shows the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and every agent of a typed case was printed in an `action: dispatch`.
- Each difference that must stay is a literal in the module docstring with its reason, and is asserted. Known: the summary, whose section counts the branch's commits and names the interactive tests; and the number of commits of the observations file, one per headless launch.
- Expected subjects, paths, ledger lines and the prompt are literals, never taken from the code under test.

**Deviations from plan:**

- Two differences the plan does not list are allowed too. Each is in the module docstring and asserted:
  - After a held push the answer is screened a second time in the terminal, at its archived path, and the digest names the pair there. The docs-phase suite already allows the second screen; the digest's path follows from the same early archiving.
  - The typed run commits its observations at the end of each later call that has more, so after a question that follows the `Do` step it makes one commit more than the headless run, whose count is not always one per launch either: a drive that commits them at their step and observes something afterwards commits them twice.
- The open entry of the failed completion check is `P0`. Any other open entry has its own row run again, or is refused before the check.
- A third case goes from the task prompt to the end, with the QA phase on, because only there does the summary's mark of the interactive tests differ. In it the user types the command once more after those tests.
- **Assumption:** the held push is planted as a real unpushed workflow file, since the statistics row ends at its commit and only the check after the row sees the hold. Reversible: one helper of the new suite.
