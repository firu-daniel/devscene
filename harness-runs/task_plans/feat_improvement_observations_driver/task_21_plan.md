### Task 21 — Drive the observations end to end, with stubbed agents and a real kill

**Goal:** Prove the branch's behaviour through the real command and the real engine loop, with agents, the commit wrapper, the push script and the restore script stubbed.

**Depends on:**

- Task 2: the shipped wrapper leaves the observations file out of unit commits. The stub wrapper here must do the same.
- Task 9: a drive creates the file after its branch check and commits it at its end.
- Tasks 10, 11 and 12: the headings `Agent sessions had refused tool calls`, `The plan writer reported stale or missing conventions documents`, `Agent sessions of this drive` and `Work was redone after a resume`, each once per drive.
- Task 16: the headings `A unit needed three or more review rounds`, `A phase or reviewer changed nothing`, `A unit's commit changed only its index` and `A unit was closed without a fix`.
- Task 20: the row after the statistics, owning `Do`, handing off at `Dc`, narrated `[obs-drive] `.

**The existing pieces.** `tests/test_statistics_drive.py` has a wrapper that commits for real; `tests/fake_planning_agent.py` plays each agent from planted steps; `tests/drive_scripts.py` plants the push and restore stubs. Extend a support module where a step is missing, such as one that waits until a named file exists, and keep its present callers unedited.

### Targets

- `devscene-flow-host/tests/test_observations_drive.py` (new)
- `devscene-flow-host/tests/test_observations_kill.py` (new)
- `devscene-flow-host/tests/fake_planning_agent.py`

**Work:**

- [ ] **The live file** (`test_observations_kill.py`). The first agent of a new run finds the file present. With one agent's refused calls recorded and the next agent held open, the file on disk names the first while the drive still runs.
- [ ] **The kill** (same file). The command runs as a child process and is killed with `SIGKILL` at that point. The next drive keeps the entry once, records the cut-off session as redone work, and commits both. A second case puts the tracked file back to its committed text between the two drives, as the watchdog's reset does, and expects the same.
- [ ] **How a drive ends** (`test_observations_drive.py`). A park, a PAUSE, a time stop through `HARNESS_JOB_DEADLINE_EPOCH` and a fault each leave the recorded entry in a commit. Reviewers of one round that each have refused calls are all counted in one entry.
- [ ] **The closing step** (same file). After the statistics, one drive writes the closing entries, commits them with `Do` ticked, and hands off at `Dc`. A run with every counted condition has each heading once, and a clean run has none of them. A drive halted between the write and the commit, then resumed, adds no duplicate. Staleness from a planning drive is in the file after a later drive's closing step.
- [ ] **Failure** (same file). With the wrapper refusing the observations commit, and with the observations directory not writable, the cause is logged, `Do` is ticked by its own commit, no question is written and the drive hands off at `Dc`. A push that fails on the closing commit is noticed after the tick and still reaches the file. No committed version of the file, in any case here, holds the worktree, the main checkout, the home directory or the temporary root.

**Verification:**

- `tests/test_observations_drive.py` and `tests/test_observations_kill.py` pass.
- No case sleeps for a fixed time or asserts a duration: the held agent waits on a file, and the test waits on the observations file, each with a deadline that fails the case.

**Deviations from plan:**

- The run both suites drive is planted by a new support module, `devscene-flow-host/tests/observed_run.py`, which is not in `### Targets`. Without it the wrapper, the ledger and the drive helpers would be copied into both test files.
- With the observations directory not writable, `Do` is not ticked by a `ledger-flip` commit. `commit-on-branch.sh` skips a path that does not exist, so the `observations --flip Do` commit lands holding the ledger alone, under the subject `chore: Log improvement observations for <branch>`. The stub wrapper does the same, and the case asserts that commit's files.
- "Halted between the write and the commit" is a `SIGKILL`, sent by the stub wrapper when the closing commit is called: the graph's `atomicWithPredecessor` leaves no PAUSE between the two nodes.
- **Assumption:** the not-writable case is skipped for root, which can write to a read-only directory; reversible, since it is one `skipif`.
