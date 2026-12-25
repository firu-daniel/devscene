### Task 6 — Keep the end-of-run fixes apart from the user's changes

**Goal:** Let the end-of-run step run in a checkout the user works in: the configured checks are applied and their fixes committed, and no change of the user's is committed or put back with them.

**Where this task stops.** It adds an option to the step. Task 7 sets it for a terminal run; the run driver never does.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_parks.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/users_changes.md` (new)
- `devscene-flow-host/tests/test_end_of_run_step.py`
- `devscene-flow-host/tests/test_end_of_run_parks.py`

**Work:**

- [ ] `EndOfRunRequest` gains `users_checkout: bool = False`. With `False`, the step's calls, commits, record and questions are as they are today.
- [ ] With it set, before the first fix of a step that has no record yet, any uncommitted change in the tree parks through a new `users_changes_park`, and the fix does not run. A step whose checks all pass runs no fix and never asks. So a record is only ever written over a clean tree, and every path that differs from it later is the fix's.
- [ ] With it set, a step that parks clears its record once the fixes it owed are committed, where a headless step writes it again. A correction the user leaves uncommitted while answering is then the user's: the next call's checks pass over it, and it is not committed. When a check still fails and a fix is due, the rule above asks the user to commit first.
- [ ] A record that exists when the step starts belongs to a fix that was cut short, by this route or by a headless run, and is finished as today, its workflow files put back included.
- [ ] `users_changes.md`, a template read as package data like its neighbours, with the title `End-of-run check <name> needs a fix, and you have uncommitted changes`. It names the check, lists the changed paths, at most 20 and then how many more, says that a fix could mix with them, and asks to commit them or move them away, ending in one `## Q1 — …` question. Update both module docstrings.

**Verification:**

- `test_end_of_run_step.py`, new cases with the option set:
  - a passing check over an edited tree passes, and the edit is still uncommitted;
  - a failing check over an edited tree parks with the new question, and the fix script was not started;
  - after the user commits, the next call runs the fix and commits exactly its files;
  - a check that still fails after its fix parks; a correction left uncommitted lets the next call pass, with no commit made and the correction's bytes on disk;
  - a step killed between a fix and its commit commits that fix on the next call.
- `test_end_of_run_parks.py`: the new question's title and body, each a literal.
- The cases without the option pass with no expected value changed.

**Deviations from plan:**

- **Assumption:** "any uncommitted change" leaves out two kinds of file that `uncommitted_changes` reports in a checkout nobody has edited: one git would store as what `HEAD` holds (line-ending conversion), and one at `HEAD` under a filter driver (such as Git LFS). Counting them would park such a checkout for good, since a commit does not clear them. The cost: a real uncommitted edit to a filtered file is not asked about. It is in the record, so it is not committed unless a fix changes the same file, and the commit wrapper refuses that file. Reversible: one helper, `_users_changes`. So a record may hold those files, and "a clean tree" means clean but for them.
- The record is cleared before the park's question is written, not after, so a step killed between the two leaves no record that would claim the user's next edit.
