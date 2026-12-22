### Task 7 — Let `ClarificationDigestFunctions` serve a round's entry and leave no modified digest behind

**Goal:** Make the task run's digest functions work for a user-review round: they commit and tick the entry they are given, and after a failure on a round no digest stays modified or staged, so the next launch's working tree check does not park on it.

**Depends on:** Task 6: `records/ledger.py` → `REVIEW_DIGEST_ENTRY` (`"R5c"`), which `flip_ledger_entry` and `PUSH_PROBLEMS` now take.

**Why a round needs more than the entry.** The setup row of a round runs `check_tree` on every launch, and it parks on a tracked file that differs from `HEAD`, a newly staged one included. A task run has no such check. Once `R5c` is ticked, a modified digest parks the round (Task 8's exemption ends with the tick), so a failed step must not leave one. Two leftovers exist today:

- `write` fails while an earlier stopped drive's uncommitted blocks are on disk: `not_written` ticks the entry and leaves the file modified.
- the digest commit fails on a lasting ref lock and `HEAD` holds no digest yet: the new file stays staged.

**What must not change.** With the defaults, every outcome, log line, observation, wrapper call and leftover of a task run is as it is now: no existing case of the suite is edited except its header.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py`
- `devscene-flow-host/tests/test_clarification_digest_step.py`

**Work:**

- [ ] **The entry.** `ClarificationDigestFunctions.__init__` gains the keyword `entry: str = CLARIFICATION_DIGEST_ENTRY`, used wherever the class names `CLARIFICATION_DIGEST_ENTRY` now: the `--flip`, `landed_wrong_reason`, `log_landed`, `report_push` and `tick_entry`.
- [ ] **The clean tree.** It gains the keyword `leave_clean: bool = False`. With it true, after `not_written` and after `not_committed`: a digest `HEAD` holds goes back to its bytes at `HEAD`, and one `HEAD` does not hold is unstaged and stays on disk untracked, through `host/docs_files.py` → `unstage(repo_root, [rel])`. The order after `not_committed` is the present one, the unstaging coming where the put-back answers that `HEAD` holds no file. A failure of either is `NOT_PUT_BACK_LINE` and changes no outcome, as now. An untracked digest is never deleted: it may hold blocks an earlier run wrote.
- [ ] **The docstring** states both keywords, says that a round passes them and a task run neither, and gives the reason for `leave_clean` in one sentence. *"The `task_clarification_digest` graph's function nodes"* also names the round's graph, whose function names are the same.
- [ ] **Tests**, each expected value a literal, `_Run` gaining the two keywords. With `entry="R5c"`: the commit call carries `--flip R5c`, the tick call `--entry R5c`, and a return block flipping `R5c` is `committed` while one flipping `Dc` is `not_committed`. With `leave_clean=True`: an unwritable or unreadable write over a tracked digest with uncommitted blocks answers `not_written` and leaves `git status --porcelain` empty for it; a lasting ref lock on a digest the test has staged and `HEAD` lacks answers `not_committed`, leaves the text on disk and reports it as `??`; a refused commit of a tracked digest puts it back; an unstage that fails is one `NOT_PUT_BACK_LINE`. With `leave_clean` left out, the staged new digest stays staged. The header states the round's rule.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_clarification_digest_step.py` passes, with no existing case's expectation edited.
- `git grep -n "CLARIFICATION_DIGEST_ENTRY" -- devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py` shows the import, the default and the docstring only.
