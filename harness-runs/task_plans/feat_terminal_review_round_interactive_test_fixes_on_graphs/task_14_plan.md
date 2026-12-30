### Task 14 — Prove that the user's changes survive these fixes

**Goal:** Prove, in a run copy and in the main checkout, that a change of the user's stays out of the commits of these fixes, and that an edit of the round's review file during them is screened before the next agent starts.

**Depends on:** Task 8, whose `drive_session` plays the fixes' agents; Task 9, after which the round goes through its fixes in one series of calls.

**Do not repeat.** `test_terminal_fixes_users_changes.py` proves for the round's other fixes, over the same loop, a file both changed, an edit while an agent is out, an index edited by hand and a tick set by hand. `test_terminal_tests_users_changes.py` proves an edited list of a failed test round for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_users_changes.py`

**Work:**

- [ ] Replace `test_only_the_sessions_commit_of_a_fix_takes_the_users_changes`: the changes made before the round and those made while its fixes are under way stay as the user has them around every call, in every checkout of the file's parameter, and the commit of the fix holds the fix's file, its review and the list alone. One of the user's files lies in the list's folder and one in the finding's review folder.
- [ ] One case for the input files: an edit of the current review file while a reviewer of these fixes is out is screened after the passed fix is committed and before the next implementer goes out, and a newer review file added then starts no round until this one is over. It proves that this row is bound to the ledger's round.
- [ ] Bring the header in line: the exception for the session's commit is gone.

**Verification:**

- `test_terminal_round_tests_users_changes.py` passes.
