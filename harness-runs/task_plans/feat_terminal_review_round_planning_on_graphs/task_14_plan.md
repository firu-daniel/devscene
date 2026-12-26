### Task 14 — Prove the user's changes survive a round's planning

**Goal:** Prove, in a run copy and in the main checkout, that a change the run did not make is neither discarded nor committed, and that an edit of a screened file is screened before an agent works from it.

**Depends on:** Task 11: `round_planning_run.py`. Tasks 2, 5 and 6 built the behaviour: the run asks before it would commit or put back a file of the user's, and goes on once the user committed it or moved it away.

### Targets

- `devscene-flow-host/tests/test_terminal_round_users_changes.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] `round_planning_run.py`: the run copy may be the main checkout itself, one checkout with its scripts committed.
- [ ] Each case runs in both kinds of checkout, with an edit made at one of these moments: before the first call, while the screen's reviewer is out, while the writer is out, while the gates are out, and between a stop and the next `run`. The files: a source file, `lessons.md`, the plan's index, a finding's file, a gate's findings folder, a revision note, and an untracked file outside the state directory.
- [ ] A line the user adds to `lessons.md`: asked about once and kept, whether the writer adds lessons of its own or none, and the later lessons commit holds the run's lines alone once the user has committed theirs.
- [ ] A review file and the task prompt, edited at each of those moments: screened before the next agent, then committed as today. An unsafe edit ends the run with the file named, and the agent is not started.
- [ ] The cases in which the run cannot tell the edit from its own, each asserted as what happens today so that the documentation can list them: an edit of a file its agent is writing at that moment, one made between a killed call and the next, and one made after a headless run was killed, before a session takes over.

**Verification:**

- Every case compares the user's bytes on disk and every commit's tree, and states the question's text as a literal.
- No case uses `git stash`, a reset or a restore on a file of the user's: the wrapper records every git command the run issues.

**Deviations from plan:**

- The commit wrapper sees only its own git calls, so a `git` placed first on `PATH` records every command instead, the flow host's included. It also records the test's own commands, which therefore use none of the refused ones either.
- What happens today differs by file in two of the cases the run cannot tell apart, for the documentation to list. After a killed call, an edit of the plan's files, a revision note or the findings folder is committed, and one of `lessons.md` is put back to `HEAD`. After a killed headless run whose writer was out, every such edit is put back but one in the findings folder, which is committed.
- **Assumption:** the user's "moved it away" is proved for an untracked file only, one per question that offers it, since the questions offer it for a file no commit holds. Adding a case is one more parameter.
