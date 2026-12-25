### Task 10 — Prove the user's changes survive, in a run copy and in the main checkout

**Goal:** Prove that a task run typed in a terminal neither discards nor commits a change the user made, apart from an edit of the task prompt, which it screens and then commits.

**Depends on:** Task 8 (`task_planning_run.py`, its planted run and stand-in for the session). The behaviour is Task 3's and Task 5's: before a planning commit, files of the user's under its paths are asked about with *"you have uncommitted changes in files this run would commit: <paths>. Commit them or move them away, then answer."*

### Targets

- `devscene-flow-host/tests/test_terminal_task_users_changes.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] `task_planning_run.py`: make the run copy the main checkout too, as the docs suites do, so that every case below runs in both.
- [ ] Changes the run has no business with: an edited source file, the same one staged, an untracked file outside the state directory, and another branch's story index. The run reaches the committed plan and asks nothing, and each file is byte for byte as the user left it, staged where it was staged.
- [ ] Changes in the run's way: a story index edited while only the reviewers are out, a hand-written story index before the first run, and a review file edited while the run waits at a question. The run asks before the commit; after the user committed or moved the file, the answer goes on in the same session, and no commit of the run's holds the edit.
- [ ] A pause with such an edit on disk: no partial commit is made, and the edit is still there.
- [ ] The task prompt, edited before the run, and edited while an agent is out: it is screened before the next agent goes out and committed alone, as `chore: Commit re-screened input edit for feat_x`. An unsafe edit ends the run with `reason: unsafe`, and a reply does not let it go on.

**Verification:**

- Each case compares the working tree, the index and every commit's files with literals.
- The module docstring lists what cannot be told apart and is therefore not tested: an edit of a file its agent is writing at that moment, and one made between a killed call and the next.

**Deviations from plan:**

- **Assumption:** "the answer goes on in the same session" is played by a second `drive_session` call, which types `run` again before it gives the reply. An `ask`'s `then:` is that same `run` command, and `test_terminal_docs_users_changes.py` does the same. Reversible: test code only.
